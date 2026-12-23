"""Surface responses, aggregate fracture, brittle plates and fluid impacts."""
from acoustics import *
from foley import dull, sleeve, click, spring
from reports import band
from dataclasses import dataclass

@dataclass(frozen=True)
class Surface:
    seconds:float
    family:str
    fundamental:float
    ring:float
    thud:float
    edge:float
    spray:float
    cut:float
    level:float

# In the same order as EStuff, then the separate Splash cue.
SURFACES={
    'Soil':    Surface(.328,'sand',  269.,.008,171.,-10.6,-7.2,10700.,-16.2),
    'Rock':    Surface(.403,'stone',1190.,.019,293., -4.1,-7.1,16300.,-14.9),
    'Tree':    Surface(.367,'wood',  207.,.017,154., -7.3,-8.6,11900.,-15.6),
    'Shrub':   Surface(.309,'wood', 1107.,.006,374., -8.1,-1.7,14800.,-19.8),
    'Timber':  Surface(.353,'wood',  341.,.022,242., -6.0,-6.8,13700.,-15.4),
    'Plaster': Surface(.431,'stone', 849.,.009,319., -7.0,-3.3,13600.,-16.1),
    'Concrete':Surface(.383,'stone', 705.,.013,257., -4.7,-6.2,15300.,-14.8),
    'Roof':    Surface(.476,'tile',  764.,.041,374., -6.3,-4.8,14300.,-15.1),
    'Metal':   Surface(.512,'plate', 586.,.071,227., -3.2,-9.6,15700.,-15.6),
    'Cloth':   Surface(.247,'soft',  298.,.007,158., -9.1,-9.7, 7560.,-15.5),
    'Glass':   Surface(.699,'glass',1647.,.077,483., -4.1,-2.0,17000.,-16.2),
    'Fuel':    Surface(.488,'plate', 246.,.059,150., -5.3,-8.9,13500.,-15.8),
    'Plank':   Surface(.374,'wood',  431.,.029,334., -5.4,-5.7,13700.,-15.6),
    'Stone':   Surface(.378,'stone', 940.,.019,219., -5.2,-6.8,15600.,-14.6),
    'Pavement':Surface(.349,'stone', 642.,.009,184., -6.1,-6.7,12100.,-15.3),
    'Sandbag': Surface(.296,'sand',  297.,.011,135.,-12.1,-7.6, 8400.,-16.9),
    'Wheel':   Surface(.419,'soft',  249.,.022,141., -7.8,-7.7,11700.,-16.7),
    'Water':   Surface(.504,'water', 784.,.021,259., -7.1,-2.1,13200.,-16.5)
}

def plate(r,f,decay,seconds,crystal=False):
    """Excite flexural resonances of a supported plate at a random impact point.
    High modes are broader and decay earlier. Different impact points leave
    different families of modes nearly silent.
    """
    t=clock(seconds)
    ratio=r.uniform(.65,1.35)
    x,y=r.uniform(.12,.87,2)
    a=t*0.
    for i,j in np.ndindex(9,8):
        u,v=i+1,j+1
        hz=f*(u*u+v*v*ratio)/(1.+ratio)
        hz*=r.uniform(.963,1.037)
        if hz>16700:continue
        gain=np.sin(pi*x*u)*np.sin(pi*y*v)
        gain*=r.uniform(.78,1.15)*(f/hz)**(.33 if crystal else .48)
        hold=decay*(f/hz)**r.uniform(.15,.43)*r.uniform(.72,1.29)
        n=min(len(t),count(hold*6.))
        tn=t[:n]
        a[:n]+=gain*np.sin(tn*tau*hz+r.uniform(-.45,.45))*np.exp(-tn/hold)
    # A short dispersion separates the direct tick from the resonance.
    shade=blank(.007)
    for k in range(19):shade[r.integers(1,len(shade))]+=r.uniform(-.14,.14)
    shade[0]=1.
    a=signal.fftconvolve(a,shade)[:len(t)]
    return setlevel(fade(a,.00009,.029),-6.,7.)

def splinter(r,secs,f,hold):
    """Irregular fracture followed by high-pitched smaller fibers breaking."""
    x=blank(secs)
    fs=[(f,-.2,1.0),(2.756*f,-1.,.72),(5.424*f,-3.,.57),(8.914*f,-6.,.41),(13.33*f,-8.,.46)]
    body=modes(r,secs,fs,hold,.089)
    play(x,.0,setlevel(body,-6.,5.))
    tree=stipple(r,secs*.73,r.integers(16,25),(1085.,7840.),.0024)
    play(x,.0,setlevel(tree,-12.,5.))
    for j in range(9):
        delay=r.exponential(.021)
        freq=r.uniform(910.,3100.)
        noise=gas(r,.041,freq,.0023,-3.9,.76)
        fib=modes(r,.041,[freq,freq*2.71,freq*5.32],.0029,.05)
        play(x,delay,setlevel(noise+.7*fib,-13.-delay*83.,3.))
    return setlevel(fade(x,end=.019),-6.)

def shards(r,secs,crystal=False):
    """Clusters of chips settle, fall and scatter at slower rates."""
    x=blank(secs)
    groups=91 if crystal else 45
    for j in range(groups):
        k=j/groups
        # The nearest splinters arrive promptly, lighter ones continue to rain down.
        at=r.uniform(.0,.013)+secs*.834*k**1.67
        f=r.uniform(1900.,7300.) if crystal else r.uniform(790.,2850.)
        ring=r.uniform(.0049,.0197) if crystal else r.uniform(.0018,.0056)
        fs=[(f,0.,1.0),(f*1.67,-4.,.72),(f*2.99,-9.,.54)]
        y=modes(r,ring*5.3,fs,ring,.097)
        impact=norm(shot_tick(r,high=13900. if crystal else 7340.,life=.00119))
        play(y,0.,impact,-4.3 if crystal else 5.7)
        dbv=-7.-13.*k+r.uniform(-4.1,3.8)
        play(x,at,y,dbv)
        if r.uniform()<.36:play(x,at+r.uniform(.016,.052),y,dbv-7.)
    return setlevel(fade(x,end=.026),-6.)

def stone(r,kind,pitch):
    f={'Rock':1.32,'Stone':1.02,'Pavement':.744,'Concrete':.866,'Plaster':1.56,'Roof':1.231,'Glass':1.68,'Soil':.82}.get(kind,1.)
    s=f*pitch*r.uniform(.952,1.056)
    a=take('brick',.81319,.108/s,s,177.,14800.,.0004,.022)
    b=take('brick',.77034,.031/s,s,341.,15200.,.00019,.009)
    # Stagger the cleaner heel just behind the main fracture.
    c=blank(.138/s+.019)
    play(c,.001,setlevel(a,-6.1,5.))
    play(c,r.uniform(.008,.025),setlevel(b,-10.9,5.))
    return c

def shot_tick(r,high=14700.,life=.003):
    s=max(.022,life*6.)
    x=band(r,s,1710.,high,life,.00008)
    y=band(r,s,487.,1430.,life*1.243,.0001)
    return setlevel(x+.821*y,-6.,3.)

def squeeze(r,secs):
    x=blank(secs)
    # Discontinuities in the torn fabric, with much denser brushing noise in between.
    play(x,.0,stipple(r,secs*.8,44,(476.,7330.),.00196))
    play(x,.0,sleeve(r,secs*.77,1.26,.19,1.29),3.7)
    play(x,.0,sleeve(r,secs*.38,.86,.27,.68),2.2)
    sheets=take('paper',r.uniform(.536,.942),secs*.89,r.uniform(1.03,1.76),218.,12140.,.003,.027)
    play(x,.0,setlevel(sheets,-3.3))
    return setlevel(fade(x,end=.024),-6.)

def rinse(r,secs):
    """Impact cavity, spray sheet, then the individual ringing air pockets."""
    x=blank(secs)
    t=clock(secs)
    splash=grain(r,secs,430.,1650.,2)+.744*grain(r,secs,1930.,6740.,2)
    splash+=.39*grain(r,secs,6330.,11900.,2)
    splash*=ease(t,.0,.009)*np.exp(-t/.053)*drift(r,secs,32.,1.84)
    play(x,0.,setlevel(splash,-6.))
    play(x,.003,setlevel(gas(r,.128,412.,.013,-3.1,.71),-5.3))
    bubbles=blank(secs)
    for j in range(103):
        at=.013+secs*.83*r.uniform(0.,1.)**1.9
        # Smaller pockets are more numerous and rise in pitch as they collapse.
        f=np.exp(r.uniform(np.log(460.),np.log(5430.)))
        hold=r.uniform(.0021,.0081)*(1040./f)**.43
        b=clock(hold*7.9)
        phase=tau*f*(b+r.uniform(.043,.142)*b*b/hold)
        drop=np.sin(phase)*np.exp(-b/hold)*ease(b,0.,hold*.08)
        play(bubbles,at,drop,-35.*at+r.uniform(-7.,1.4))
    play(x,.0,setlevel(bubbles,-12.1))
    play(x,.005,setlevel(stipple(r,.261,88,(1440.,9520.),.0023),-10.9))
    skin=take('water',r.uniform(.001,.007),secs,r.uniform(1.63,2.13),330.,13800.,.002,.127)
    skin*=np.exp(-np.arange(len(skin))/(RATE*.134))
    play(x,.002,setlevel(skin,-3.6))
    mist=take('water',r.uniform(.724,1.006),secs*.82,r.uniform(1.09,1.61),472.,11700.,.025,.105)
    mist*=np.exp(-np.arange(len(mist))/(RATE*.167))
    play(x,.076,setlevel(mist,-9.3))
    return setlevel(fade(x,end=.037),-6.)

def glance(r,seconds,high=True):
    """A brief spinning fragment. Small frequency changes at irregular speed."""
    t=clock(seconds)
    shift=r.uniform(.94,1.12)
    z=t/seconds
    speed=shift*((1890. if high else 1030.)+(2250. if high else 1120.)*np.exp(-z*3.1))
    speed+=np.sin(z*30.)*111.+92.*grain(r,seconds,19.,44.,2)
    phase=np.cumsum(speed)*(tau/RATE)
    x=np.sin(phase)+.48*np.sin(phase*1.772)+.231*np.sin(phase*2.53)
    x*=ease(z,0.,.12)*np.exp(-z*4.3)*drift(r,seconds,29.,2.11)
    x+=.66*band(r,seconds,1630.,4420.,seconds*.18,.002)
    return setlevel(fade(x,end=.027),-6.)

def strike(name,variant):
    key='GI'+name+str(variant)
    r=random(key)
    surface=SURFACES[name]
    family=surface.family
    scale=r.uniform(.914,1.085)
    s=surface.seconds
    f=surface.fundamental*scale
    x=blank(s)
    hard=family in ('plate','tile','stone','glass')
    # A material-dependent front replaces the uniform click of a library of hit sounds.
    tick=shot_tick(r,surface.cut,.0022 if hard else .0033)
    play(x,.0,tick,surface.edge+3.1)
    p=shock(r,r.uniform(.00016,.00043),.000063)
    play(x,.00018,norm(p),surface.edge+1.)
    play(x,.00038,dull(r,surface.thud*scale,r.uniform(.0058,.011),.61),-1.42 if hard else 0.)
    if family in ('tile','plate','glass'):
        play(x,.00084,plate(r,f,surface.ring,s,crystal=family=='glass'),-.5 if family=='plate' else -2.)
        if family in ('tile','glass'):
            play(x,.0025,stone(r,name,scale),-4.1)
            play(x,.005,shards(r,s,family=='glass'),surface.spray)
            if family=='glass':
                play(x,.006,plate(r,f*2.1,.022,.184,True),-2.6)
                play(x,.024,stipple(r,.354,96,(2900.,12500.),.0021),-13.2)
        else:
            play(x,.002,click(r,11 if variant==0 else 21,scale*.934,12300.,.091),-4.5)
            play(x,.008,spring(r,1472.*scale,.027),-7.7)
            if variant==1 or (name=='Metal' and variant==2):
                play(x,.014,glance(r,.229,variant==1),-11.4)
            if name=='Fuel':play(x,.006,plate(r,119.*scale,.077,.464),-4.8)
    elif family=='stone':
        play(x,.0,stone(r,name,scale),-.84)
        play(x,.00073,spring(r,f,surface.ring),-4.9)
        play(x,.006,shards(r,s),surface.spray-2.1)
        play(x,.011,stipple(r,s*.827,48,(624.,6820.),.0031),-13.1)
        if name=='Rock' and variant==2:play(x,.015,glance(r,.198),-9.9)
        if name=='Plaster':play(x,.008,squeeze(r,.237),-3.1)
    elif family=='wood':
        play(x,.0009,splinter(r,.222,f,surface.ring),-2.3)
        play(x,.002,stipple(r,.154,26,(943.,6140.),.0034),-12.1)
        fibers=take('paper',1.5381,.124,scale*r.uniform(1.1,1.49),190.,13420.,.002,.03)
        play(x,.0,setlevel(fibers,-5.4))
        if name=='Shrub':
            play(x,.0,squeeze(r,.224),-.71)
            play(x,.033,sleeve(r,.201,1.54,.21),-3.4)
        else:
            speed=scale*{'Tree':.962,'Timber':1.32,'Plank':1.67}[name]
            board=take('wood',.7564,.149,speed,86.,12700.,.0009,.057)
            play(x,.001,setlevel(board,-5.6))
            play(x,.002,stone(r,'Soil',scale),-11.4)
            play(x,.018,splinter(r,.114,f*1.6,surface.ring*.76),-7.9)
    elif family=='sand':
        play(x,.001,squeeze(r,.178),-4.1)
        play(x,.003,stipple(r,.208,72,(500.,7800.),.0023),-12.1)
        play(x,.002,dull(r,f,.013,.59),-.82)
        if name=='Soil':
            play(x,.008,stone(r,name,scale),-6.8)
            play(x,.047,sleeve(r,.182,1.21,.34,1.6),-10.1)
        else:play(x,.018,sleeve(r,.169,.63,.24,1.4),-5.4)
    elif family=='soft':
        play(x,.003,squeeze(r,.176),-4.2)
        play(x,.0007,dull(r,f,.01,.381),-1.5)
        play(x,.007,dull(r,113.*scale,.014,.122),-3.1)
        if name=='Wheel':
            play(x,.005,plate(r,286.*scale,.0156,.155),-5.4)
            play(x,.021,setlevel(band(r,.376,1024.,6520.,.107,.018),-13.8))
        else:
            play(x,.002,spring(r,508.*scale,.011),-8.1)
            play(x,.014,sleeve(r,.121,.81,.19,.78),-7.6)
    elif family=='water':
        play(x,.00054,rinse(r,s),1.6)
    x=color(x,57.,surface.cut,2)
    x=setlevel(x,-6.)
    wet=resound(x,r,s,-23.6 if hard else -27.1,.746,.82)
    x=microspace(x,r,-16.2 if hard else -20.)+wet
    export(key,x,-4.92 if hard else -6.6,surface.level,61.,.57,end=.042)

def build(keys=SURFACES):
    for name in keys:
        for i in range(3):strike(name,i)
    print('Rendered '+str(len(keys)*3)+' surface impacts',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('keys',nargs='*')
    args=parser.parse_args()
    build(args.keys or SURFACES)
