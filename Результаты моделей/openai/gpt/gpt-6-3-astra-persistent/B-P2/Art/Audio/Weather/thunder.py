"""Lightning reports for open sea and steep limestone coasts.

Every strike combines independent pressure waves from a jagged 3D channel
with recorded outdoor thunder and delayed, scattered returns. No rain bed
is baked into these cues. Distances are fictitious and shape the sound only.
The runtime chooses the initial sound delay from the actual flash position.
"""
from atmosphere import *

# Length, horizontal range, top of main stroke, horizontal lean, strike offset.
PROFILES=[
    (5.827,149.,1980.,(.14,-.11),.014),
    (6.438,257.,2260.,(-.12,.19),.013),
    (6.917,576.,2530.,(.11,.18),.033),
    (6.671,982.,2710.,(-.21,-.073),.047),
    (6.857,2210.,3290.,(.113,.24),.151),
    (6.617,3710.,3860.,(-.26,.127),.213),
    (6.993,5890.,4870.,(.082,-.217),.344)]
NAMES=['WThunder'+str(i) for i in range(4)]+['WThunderFar'+str(i) for i in range(3)]

def paths(r,range_m,height,lean):
    """Build a kinked main discharge and branching paths. A nearly horizontal
    segment viewed broadside reaches the listener almost at once. More radial
    sections produce the protracted roll between strong claps.
    """
    def stroke(p,h,axis,weight,width):
        chain=[np.array(p)]
        energy=[]
        q=r.normal(0.,.31,2)
        while chain[-1][2]<p[2]+h:
            q=.71*q+r.normal(0.,.221,2)
            step=r.uniform(12.,73.)*width
            v=step*(axis+q+r.normal(0.,.317,2))
            point=chain[-1]+np.array([v[0],v[1],step])
            chain.append(point)
            energy.append(weight*r.uniform(.593,1.367))
        return np.array(chain),np.array(energy)
    main,power=stroke([range_m,0.,0.],height,np.array(lean),1.,1.)
    yield main,power
    for i in range(8):
        point=main[r.integers(1,max(2,len(main)-7))]
        turn=r.uniform(-pi,pi)
        axis=np.array([np.sin(turn),np.cos(turn)])*r.uniform(.7,1.36)
        h=r.uniform(.057,.296)*height
        yield stroke(point,h,axis,r.uniform(.066,.227),r.uniform(.57,.917))

def pressure(r,profile):
    """Integrate line-source pressure at the listener and at its mirror image.
    Distribute samples into distance bands before propagation filtering.
    Longer paths reduce high frequencies and broaden the acoustic front.
    """
    s,range_m,height,lean,delay=profile
    paths_3d=list(paths(r,range_m,height,lean))
    nearest=min(np.min(np.linalg.norm(chain,axis=1)) for chain,_ in paths_3d)
    arrivals=np.zeros((8,count(s)))
    for chain,power in paths_3d:
        for i,(a,b) in enumerate(zip(chain,chain[1:])):
            segment=np.linalg.norm(b-a)
            n=max(32,int(segment/.093))
            u=(np.arange(n)+r.uniform(0.,1.,n))/n
            p=a+(b-a)*u[:,None]
            p[:,2]-=1.68
            d=np.linalg.norm(p,axis=1)
            # Ground reflection with decreasing coherence at shallow incidence.
            image=np.sqrt(d*d+6.72*p[:,2]+3.36**2)
            density=power[i]*(segment/n)*(nearest/d)**.918
            density*=1.+.117*r.standard_normal(n)
            delay_i=.00017*r.normal()*(1.+d/1340.)
            for j,distance in enumerate((d,image)):
                time=delay+(distance-nearest)/343.+delay_i
                sample=time*RATE
                lower=np.floor(sample).astype(int)
                groups=np.clip(time*8./s-.5,0.,6.99999)
                use=(lower>=0)&(lower<count(s)-1)
                k=lower[use]
                frac=sample[use]-k
                g=density[use]*(.471 if j else 1.)
                group=groups[use]
                left=group.astype(int)
                mix=easestep(group-left)
                for band,weight in ((left,1.-mix),(left+1,mix)):
                    np.add.at(arrivals,(band,k),g*(1.-frac)*weight)
                    np.add.at(arrivals,(band,k+1),g*frac*weight)
    x=blank(s)
    for i,channel in enumerate(arrivals):
        distance=nearest+(i+.3)*s/8.*343.
        life=.00287+.00419*(distance/1300.)**.68
        pulse=shock(r,life,.000083+.00024*(distance/2200.),.084)
        pulse-=np.mean(pulse)
        pulse/=np.sqrt(np.sum(pulse*pulse))
        # The pressure history is convolved once per band, preserving
        # fine timing among all branches and both ground paths.
        hz=6830./(1.+distance/661.)**1.21
        early=signal.fftconvolve(channel,pulse)[:len(channel)]
        x+=color(early,26.,hz,3)
    # Secondary strokes follow broadly similar paths. A slower, decelerated
    # surface return has more low-end energy and a different time profile.
    y=x.copy()
    for i in range(r.integers(1,4)):
        at=.034+(i+.17)*r.uniform(.048,.089)
        transform=bend(color(x,45.,1390.*r.uniform(.67,1.31)),r.uniform(.979,1.016))
        play(y,at,transform,-7.41-3.237*i)
    return fade(y,.003,.43)

def branch_crack(r,kind):
    """Fast pressure sheets and high-frequency streamer crackle at close range."""
    scale=(1.,1.4,1.88,2.4)[kind]
    s=.473*scale
    x=blank(s)
    n=(9,7,5,4)[kind]
    for j in range(n):
        at=.0 if j==0 else .002+r.exponential(.057*scale)
        width=r.uniform(.000231,.000741)*scale
        q=shock(r,width,width*.09,.24)
        spread=grain(r,.041,1170./scale,11400./scale,3)
        spread*=np.exp(-clock(.041)/(.00274*scale))
        q+=.173*norm(fade(spread,.00004,.009)[:len(q)]) if len(q)<=len(spread) else 0.
        weight=-r.uniform(1.,8.)-at*23./scale if j else 0.
        play(x,at,q,weight)
        play(x,at+r.uniform(.0019,.0063),-color(q,561.,7630./scale),weight-5.31)
    t=clock(s)
    bed=grain(r,s,530./scale,2910./scale,3)+.61*grain(r,s,2270./scale,7210./scale,3)
    bed*=ease(t,.0,.004)*np.exp(-t/(.067*scale))*drift(r,s,66.,2.11)
    x+=.096*bed
    return fade(color(x,220./scale,13900./scale),.00011,.068)

def echoes(r,source,s,strength,kind):
    """Ridge returns and a diffuse lower-frequency shoreline wash."""
    ir=blank(s)
    scale=(.917,1.19,.811,1.43,1.67,1.11,1.84)[kind]
    # Path excess, fraction of a second of scatter, relative strength.
    for i,(when,spread,gain) in enumerate([
            (.043,.007,-2.16),(.107,.013,-3.17),(.211,.018,-5.7),
            (.301,.027,-3.67),(.457,.056,-6.01),(.642,.043,-4.71),
            (.917,.071,-6.731),(1.21,.097,-9.6),(1.62,.12,-13.6),
            (2.18,.16,-14.81),(2.749,.186,-18.641),(3.36,.213,-23.9)]):
        at=when*r.uniform(.799,1.18)*scale
        if at>=s:break
        width=spread*scale*r.uniform(.813,1.41)
        z=blank(width*5.7)
        times=np.rint(r.exponential(width,count(width)*2)*RATE).astype(int)
        times=times[times<len(z)]
        weights=r.normal(0.,1.,len(times))*np.exp(-.423*times/(width*RATE))
        np.add.at(z,times,weights)
        z=color(z,28.,(3210./(1.+at*2.7))*(.71 if kind>3 else 1.),3)
        z/=np.sqrt(np.sum(z*z))
        play(ir,at,z,gain+r.uniform(-1.7,1.7))
    core=fade(source[:count(1.83)],.0003,.527)
    x=signal.fftconvolve(core,ir)[:count(s)]
    return setlevel(fade(x,.001,.636),strength,117.)

def station(name,at,s,speed,lo,hi,lead,decay):
    x=fragment(name,at,s,speed,lo,hi,.002,decay,3)
    if lead>0:x*=ease(clock(s),0.,lead)
    return x

def front(kind):
    name=NAMES[kind]
    r=random(name)
    profile=PROFILES[kind]
    s,_,_,_,delay=profile
    t=clock(s)
    x=blank(s)
    # Each strike has a different primary weather recording, bearing,
    # secondary discharge and field decay. Only the opening of the loud
    # rain-on-roof recording supplies an unpitched textural band.
    hero=[
        ('crack',.811,3.664,.957,36.,6590.,.0011,.51),
        ('stratford',.626,5.88,1.067,37.,5970.,.0024,.819),
        ('dry',.702,6.314,.944,36.,5170.,.0034,.863),
        ('clap',.129,5.91,.833,84.,3210.,.011,1.016),
        ('boomer',1.281,6.69,.963,36.,1480.,.087,.781),
        ('frog',2.716,6.193,.843,83.,717.,.317,.817),
        ('valley',1.009,6.468,.794,47.,936.,.187,.93),
    ][kind]
    main=station(*hero)
    if kind==1:
        # A particularly bright second return falls clear of the main stroke.
        main*=amp(-3.3*ease(clock(duration(main)),1.373,1.71))
    if kind==2:
        main=eq(main,(313.,-1.6,.873),(1150.,-1.88,.714))
    if kind>=4:
        mt=clock(duration(main))
        main*=amp(-9.61*ease(mt,2.41,6.1))
    play(x,.0,setlevel(main,-5.7 if kind<4 else -7.01,77.))
    # Select a different contour for the roll following the leading crack.
    # These are narrow bands with the direct rain, traffic and birds removed.
    rolls=[
        ('boomer',2.283,5.621,.893,46.,581.,.241,1.16),
        ('frog',3.199,5.994,.786,66.,724.,.149,1.17),
        ('valley',1.111,6.59,.839,39.,523.,.094,1.343),
        ('boomer',4.164,6.237,.783,38.,869.,.109,1.037),
        ('dry',1.886,5.97,.858,66.,417.,.091,1.27),
        ('boomer',10.181,6.238,.948,33.,463.,.243,1.646),
        ('frog',3.521,6.338,.727,51.,576.,.419,1.546)
    ][kind]
    lower=station(*rolls)
    lt=clock(duration(lower))
    lower*=amp((-11.64 if kind<4 else -9.43)*ease(lt,.631,5.61))
    lag=(.133,.517,.273,.157,.296,.113,.39)[kind]
    play(x,lag,setlevel(lower,(-11.63,-10.54,-8.89,-7.63,-10.31,-8.49,-10.37)[kind],136.))
    # Pressure front from the open channel, including the reflected path.
    channel=pressure(r,profile)
    channel=eq(channel,(63.,2.43,.93),(174.,-1.11,.714),(553.,-1.73,.936))
    # Diffuse streamers later in the stroke sit below the main crack.
    channel*=amp((-7.33 if kind<4 else -4.283)*ease(t,.173,2.31))
    x+=setlevel(channel,(-7.91,-8.71,-9.44,-10.23,-12.63,-13.14,-14.87)[kind],57.)
    if kind<4:
        crack=branch_crack(r,kind)
        play(x,delay,setlevel(crack,(-7.31,-8.71,-10.94,-13.41)[kind],18.))
        # Small late crack and filtered return from other current filaments.
        if kind in (0,1,2):
            alt=station('close',2.108,.661,.973+.081*kind,841.,3510.,.012,.197)
            play(x,(.097,.267,.032)[kind],setlevel(alt,-12.63-kind*1.6,28.))
        if kind==0:
            secondary=station('crack',4.476,2.249,1.027,41.,2130.,.024,.57)
            play(x,1.891,setlevel(secondary,-11.73,61.))
        if kind==1:
            secondary=station('dry',.711,1.81,.823,66.,3160.,.014,.546)
            play(x,.457,setlevel(secondary,-11.83,71.))
        if kind==2:
            secondary=station('stratford',2.609,1.639,.971,61.,2310.,.063,.531)
            play(x,1.134,setlevel(secondary,-10.14,73.))
        if kind==3:
            secondary=station('crack',.826,2.644,.717,61.,1330.,.031,.733)
            play(x,.019,setlevel(secondary,-8.61,71.))
    # Retain low, airy returns beyond the first sharp stroke. Vary the
    # timing and tonal slope independently of the direct beam.
    curtain=[
        ('frog',3.671,5.571,1.083,114.,934.,.079,.93),
        ('boomer',3.074,6.237,.974,78.,1830.,.061,1.03),
        ('frog',3.141,6.706,.873,99.,1217.,.103,1.11),
        ('dry',1.924,6.443,.873,122.,1190.,.043,1.19),
        ('valley',2.021,6.567,.897,121.,830.,.114,1.31),
        ('valley',1.338,6.473,1.064,117.,1140.,.344,1.36),
        ('boomer',3.133,6.417,.941,111.,1130.,.637,1.04)
    ][kind]
    back=station(*curtain)
    bt=clock(duration(back))
    back*=amp(-11.49*ease(bt,.316,5.731))
    play(x,.043,setlevel(back,(-11.54,-11.11,-9.93,-10.11,-14.46,-10.63,-11.79)[kind],171.))
    # Match the lower atmospheric body to the irregular line-source timing.
    from scipy.ndimage import uniform_filter1d
    energy=np.sqrt(np.clip(uniform_filter1d(channel*channel,count(.317)),0.,None))
    shape=unit(energy)**.61
    body=grain(r,s,27.,81.,4)+.639*grain(r,s,79.,183.,4)
    body*=shape*drift(r,s,4.73,1.38)*ease(t,.0,delay*2.214+.021)
    body*=ease(t,s,s-1.49)
    x+=setlevel(body,(-10.31,-9.41,-9.43,-7.93,-10.11,-9.67,-10.17)[kind],134.)
    x+=echoes(r,x,s,(-14.11,-15.31,-14.93,-15.21,-15.31,-15.76,-16.24)[kind],kind)
    # Keep broad low frequencies but avoid an artificial subwoofer-only event.
    x=eq(x,(57.,1.231,.811),(119.,.773,1.211),(437.,-1.173,.796),
         (1410.,-.773,.94),(3190.,-.73,.79))
    # Sound travels further along high branches, attenuating overtones.
    # Preserve the first bright crack, then gradually lower the turnover.
    air_cut=(3830.,3410.,2770.,2140.,1260.,1130.,1070.)[kind]
    air=color(x,0.,air_cut,2)
    x+=(air-x)*ease(t,.031,.491)
    if kind in (1,3):
        # The hillside views turn away from the electrical crack. Shorten
        # the upper return so staggered reflections merge into a lower roll.
        cloud=station('boomer' if kind==1 else 'frog',7.016 if kind==1 else 2.933,s,1.103 if kind==1 else 1.21,74.,947.,.097,1.37)
        cloud*=amp(-11.71*ease(t,.714,s-.816))
        x+=setlevel(cloud,-8.93,174.)
        x+=ease(t,.317,1.596)*(color(x,0.,894.,3)-x)
        x=eq(x,(211.,.84,.933),(731.,-1.31,1.13))
    x*=ease(t,s,s-1.341)
    if kind>=4:
        x*=ease(t,.0,delay)
        x=eq(x,(171.,1.341,.937),(517.,1.031,.83))
    level=(-11.41,-11.77,-12.13,-12.67,-14.23,-14.45,-14.83)[kind]
    hi=(13910.,11930.,10040.,7300.,2100.,1460.,1340.)[kind]
    return event(name,x,level,-2.67,27.,hi,.00043,.787,.651 if kind<4 else .49,77.)

def build():
    for k in range(len(PROFILES)):
        y=front(k)
        print(f'{NAMES[k]} {duration(y):.3f}s, {db(true_peak(y)):.2f} dBTP',flush=True)

if __name__=='__main__':build()
