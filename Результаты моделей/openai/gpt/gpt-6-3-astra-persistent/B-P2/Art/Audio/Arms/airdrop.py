"""Close microphones and the outdoor field returns of the two airdrop weapons."""
from acoustics import *

BIRD=(1.00239,3.00001,5.00041)
LONG=(.42292,2.16078,2.87608,3.84992)
EXTRA=('Shotgun','Bolt')

def direct(r,name,i,v):
    """Assemble a new dry shot from discrete bands and a transient pressure envelope.
    The cores are very short. Recorded clipping and the extra .12 s reports
    are kept out of the sustained air and synthetic outdoor reflections.
    """
    x=blank(.238*v.weight)
    if name=='Shotgun':
        s=r.uniform(.87,.982)
        impact=take('bird',BIRD[i%3],.091,s,282.,11900.,.000126,.028)
        t=np.arange(len(impact))/RATE
        impact*=.85*np.exp(-t/.037)+.15*np.exp(-t/.118)
        impact=eq(impact,(550.,-2.6,.716),(1080.,-.97,.811),(2570.,2.14,.91),(7310.,.745,.76))
        play(x,.00018,setlevel(impact,-12.861))
        # A second, differently angled mic contributes upper air while the
        # broad, low, ragged front fills the first 40 ms.
        side=take('center',.02004,.098,s*.944,1270.,15400.,.000084,.037)
        t=np.arange(len(side))/RATE
        side*=np.exp(-t/.0151)
        play(x,.00019,setlevel(side,-15.217))
        near=take('short',.12404,.122,.705*s,240.,1390.,.000098,.046)
        play(x,.00114,setlevel(near,-16.344))
        air=gas(r,.227,330.,.0199,-4.43,.763)
        play(x,.00159,setlevel(air,-14.056))
        t=clock(.141)
        hiss=grain(r,.141,1170.,9400.,2)*drift(r,.141,116.,4.4)
        hiss*=ease(t,.00121,.00368)*np.exp(-t/.0147)
        play(x,.0,setlevel(hiss,-18.502))
        # The stock and receiver are excited after the short, bright leading edge.
        y=mass(r,r.uniform(86.,98.),.243,1.58)
        play(x,.00619,setlevel(y,-15.481))
        thud=gas(r,.129,204.,.0216,-7.41,.84)*drift(r,.129,35.,3.2)
        play(x,.0138,setlevel(thud,-18.31))
    else:
        s=r.uniform(.894,1.022)
        edge=take('long',LONG[i%4],.098,s,96.,13800.,.000086,.041)
        edge=eq(edge,(589.,-2.7,.76),(1560.,2.,.83),(4180.,3.2,1.13))
        t=np.arange(len(edge))/RATE
        edge*=np.exp(-t/.0425)
        play(x,.00011,setlevel(edge,-12.64))
        bore=take('center',.01978,.087,s,930.,17700.,.00009,.029)
        t=np.arange(len(bore))/RATE
        bore*=np.exp(-t/.0119)
        play(x,.00006,setlevel(bore,-14.39))
        bark=take('marksman',.0001,.112,s*.776,159.,7210.,.00011,.044)
        play(x,.00119,setlevel(bark,-17.412))
        color_mic=take('woods',.39982,.164,.683*s,616.,14870.,.00013,.067)
        t=np.arange(len(color_mic))/RATE
        color_mic*=np.exp(-t/.028)
        play(x,.00044,setlevel(color_mic,-18.31))
        # A narrow, tearing initial transient separates the M93 at distance.
        snap=shock(r,.000148,.000028,.298)
        play(x,.00007,setlevel(snap,-11.08,1.84))
        play(x,.00049,setlevel(shock(r,.000346,.000041,.412),-11.79,1.92))
        slap=gas(r,.157,1910.,.009317,-4.12,.813)
        play(x,.00057,setlevel(slap,-16.631))
        shoulder=mass(r,r.uniform(69.,82.),.261,1.477)
        play(x,.00405,setlevel(shoulder,-14.24))
        play(x,.0127,setlevel(roll(r,.271,.068,135.),-21.11))
    return fade(x,.000069,.039)

def distant(r,name,i,large,secs):
    """Separate natural exterior energy from the close transient and near action."""
    x=blank(secs)
    long=name=='Bolt'
    s=r.uniform(.872,1.071)*(.845 if large else .953)
    if long:
        # Successive impacts and any unrelated background in the source are excluded.
        key=LONG[i%4]
        span=min((1.359,.642,.849,1.61)[i%4]/s,secs*.891)
        z=take('long',key+.066,span,s,132.,6740.,.037,min(.178,span*.31))
        t=np.arange(len(z))/RATE
        z*=np.exp(-t/.533)
        play(x,.037,setlevel(z,-9.41,26.))
        # The wooded mic gives a pattern of small returns over the lower terrain.
        woods=take('woods',.5147,min(1.671/s,secs-.143),s*.746,396.,6460.,.055,.248)
        t=np.arange(len(woods))/RATE
        woods*=np.exp(-t/.417)
        woods=eq(woods,(1397.,-4.1,.68),(871.,1.61,.91))
        play(x,.101,setlevel(woods,-14.2,44.))
        power=take('center',.139,min(2.42/s,secs-.077),s*.868,220.,7350.,.031,.312)
        play(x,.078,setlevel(power,-13.7,34.))
        # Extend the last audible low ridge. The lack of a sharp second onset
        # avoids confusion with another shot.
        far=take('field',.925,min(1.763,secs-.27),s*.757,105.,2786.,.12,.355)
        t=np.arange(len(far))/RATE
        far*=np.exp(-t/.631)
        play(x,.267,setlevel(far,-17.,39.))
    else:
        body=take('bird',BIRD[(i+1)%3]+.246,.398/s,s,149.,7104.,.047,.149)
        play(x,.068,setlevel(body,-11.,31.))
        field=take('center',.094,min(secs-.076,1.277),s*.749,480.,5740.,.05,.259)
        t=np.arange(len(field))/RATE
        field*=np.exp(-t/.297)
        play(x,.041,setlevel(field,-10.,25.))
        shell=take('short',.271,min(.911,secs-.162),s*.772,164.,3680.,.058,.222)
        play(x,.122,setlevel(shell,-12.99,44.))
    bed=roll(r,min(.78,secs-.117),.113 if long else .081,124. if long else 157.)
    play(x,.076,setlevel(bed,-13.19,42.))
    return fade(x,.002,min(.319,.238*secs))

def broadside(r,x):
    """Short high-energy lateral reflection, then a lower reflected pulse from the ground."""
    body=mass(r,r.uniform(74.,86.),.341,1.595)
    play(x,r.uniform(.0111,.0163),setlevel(body,-16.03,14.))
    air=gas(r,.227,337.,.0294,-2.61,.91)
    play(x,r.uniform(.015,.021),setlevel(air,-16.78,19.))
    ground=roll(r,.557,.069,117.)
    play(x,.0262,setlevel(ground,-17.167,23.))
    side=grain(r,.128,741.,4410.,2)
    side*=ease(clock(.128),0.,.0028)*np.exp(-clock(.128)/.0187)
    play(x,.017,setlevel(fade(side,end=.038),-20.39))
    return x

def ridge(r,x,large=False):
    """A low escarpment behind the shooter returns several diffuse packets after the first echo."""
    out=blank(duration(x))
    # Filter each impulse separately to avoid a pitched or repetitive delay.
    for j,(at,width,level,hz) in enumerate(((.412,.055,-33.5,4030.),(.64,.082,-36.3,3340.),
                             (.885,.085,-39.2,3010.),(1.151,.103,-43.1,2320.),(1.391,.135,-48.3,1840.))):
        length=width*3.71
        offsets=r.uniform(0.,length,round(length*13200))
        scatter=np.zeros_like(clock(length))
        np.add.at(scatter,np.minimum(np.int64(offsets*RATE),len(scatter)-1),r.standard_normal(len(offsets)))
        t=clock(length)
        scatter*=ease(t,.0,width*.67)*np.exp(-t/width)*drift(r,length,19.,1.62)
        fragment=color(fade(x[:count(.097)],end=.024),91.,hz,3)
        fragment=signal.fftconvolve(fragment,fade(scatter,end=.047))
        play(out,at+r.uniform(-.031,.032),setlevel(fragment,level+(.75 if large else .0),37.))
    return out
