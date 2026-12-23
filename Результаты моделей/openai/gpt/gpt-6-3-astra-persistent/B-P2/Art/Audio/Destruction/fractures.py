"""Break a wall, pane, support or vehicle into separately falling groups."""
from exterior import *
from impacts import splinter,shards,stone,shot_tick

BLOCK=(.111,1.428,3.209,6.167)
CREAK=(.167,4.291,5.183,10.407,18.308,20.046,21.389,26.721)
DRAG=(.331,3.816,7.53,10.96,14.608,18.037,21.663)
PLY=(2.2805,10.2278,14.9830,17.6806,20.7531,27.8837,39.2633,45.2429,48.4967,51.8612,56.6611)
TUMBLE=(.0124,1.4977,2.6427,4.1516)
STONE=(.612,1.824,3.368,4.681,6.617,8.231,9.341)
SHEET=(.0094,3.0841,5.0706)
SCRAP=(.0051,2.461,4.709,8.037,10.817,15.137)
CHIME=(1.661,2.981,4.309,5.618,6.725,7.393,8.419,8.811,9.266)
SOIL=(1.073,2.928,4.612,6.143,7.994,9.618)

@dataclass(frozen=True)
class Surface:
    freq:tuple
    hold:tuple
    modes:tuple
    scatter:float
    restitution:tuple

MATERIALS={
    'glass':Surface((1360.,8640.),(.008,.027),(1.,1.62,2.55,3.84,5.33),.24,(.327,.617)),
    'stone':Surface((423.,2460.),(.0023,.0075),(1.,1.47,2.27,3.59),.69,(.163,.481)),
    'iron':Surface((489.,2720.),(.0098,.036),(1.,1.66,2.73,3.88,5.21),.34,(.228,.523)),
    'chip':Surface((589.,3160.),(.002,.0066),(1.,2.74,5.27),.88,(.134,.344)),
    'soil':Surface((479.,3430.),(.0011,.0042),(1.,1.72,2.56),1.31,(.11,.312)),
}

SPLITS={
    'stone':(('tumble',(.0171,.621,.792,1.503,1.728,2.644,2.736,3.151,3.339,4.157,4.533)),
             ('block',(.127,1.438,3.211,3.252,3.311,3.503,6.171,6.214,6.287,6.395,6.454))),
    'chip':(('ply',(2.076,2.281,2.317,10.229,10.293,12.126,12.291,14.984,17.682)),),
    'soil':(('rocks',(.132,.425,.581,.761,.831,.903,1.036,1.107,1.477,1.629,1.729,1.831,2.121,2.394)),)
}

@lru_cache(maxsize=42)
def roughness(name,at):
    # These short recorded contacts supply the non-resonant attack. Cache a
    # low-passed window so small changes of speed keep the close transients.
    return norm(track(name,at,.066,1.,217.,13910.,.00031,.024))

def sprinkle(a,r,material,tone):
    if material not in SPLITS:return a
    group=SPLITS[material]
    name,times=group[int(r.integers(0,len(group)))]
    src=roughness(name,float(r.choice(times)))
    offsets=np.arange(len(src))/(r.uniform(.738,1.224)*tone)
    t=np.arange(min(len(src),round(offsets[-1])))
    grain=np.interp(t,offsets,src)
    y=fade(grain,.00013,.006)
    play(y,.00063,a,-17.5 if material=='chip' else -13.1)
    return norm(y)

def rain(r,seconds,material='stone',number=100,tone=1.,dense=False):
    """Sample a distribution of arrivals. Each piece keeps its resonances and
    restitution across its bounces as its flight intervals shrink.
    """
    s=MATERIALS[material]
    x=blank(seconds)
    floor=seconds*.093
    for j in range(number):
        height=r.uniform(.0,1.)
        arrival=floor*r.uniform(.047,.426)+seconds*.741*height**(1.74 if dense else 1.31)
        f=tone*np.exp(r.uniform(np.log(s.freq[0]),np.log(s.freq[1])))
        f*=.914+.247*height
        decay=r.uniform(*s.hold)*(1200./f)**.316
        n=count(min(.173,decay*5.61))
        t=np.arange(n)/RATE
        a=np.zeros(n)
        for k,rise in enumerate(s.modes):
            pitch=f*rise*r.uniform(.961,1.039)
            if pitch>17400.:continue
            ph=tau*pitch*t+r.uniform(-.31,.31)
            a+=np.sin(ph)*amp(r.uniform(-2.8,.4)-2.4*k)*np.exp(-t*(1.+.26*k)/decay)
        a+=s.scatter*r.standard_normal(n)*np.exp(-t*3./decay)
        a=sprinkle(norm(a*ease(t,.0,.000136)),r,material,tone)
        q=r.uniform(*s.restitution)
        gain=r.uniform(-9.,.0)-6.7*height
        if not dense:gain-=4.6*height
        interval=arrival*q*r.uniform(.48,1.013)
        for b in range(4):
            play(x,arrival,a,gain)
            if interval<.0057 or arrival+interval>seconds-.016:break
            arrival+=interval
            interval*=q*r.uniform(.867,1.083)
            gain+=db(q)*.784+r.uniform(-2.1,1.29)
    cutoff={'glass':15800.,'stone':8930.,'iron':13300.,'chip':10100.,'soil':7400.}[material]
    return fade(color(x,123.,cutoff),.001,min(.154,.173*seconds))

def grit(r,k,secs=.809,tone=1.):
    y=blank(secs)
    j=k%len(SOIL)
    source=track('soil',SOIL[j],min(.487,secs),tone*.833,1330.,15200.,.021,.067)
    layer(y,.016,source,-8.7)
    b=track('rocks',STONE[k%len(STONE)],secs*.939,.767*tone,493.,13520.,.014,.078)
    layer(y,.019,envelope(b,.006,.031,secs*.346),-8.6)
    layer(y,.032,mist(r,secs*.88,421.,3390.,.023,.047,secs*.262,3.4),-12.4)
    layer(y,.0,rain(r,secs,'soil',71,tone),-11.8,9.)
    return fade(y,.003,min(.177,.196*secs))

def masonry(r,k,seconds=1.282,tone=1.):
    x=blank(seconds)
    s=tone*r.uniform(.893,1.072)
    # First fracture, separated neighboring blocks, then aggregate spilling out.
    layer(x,.0004,stone(r,'Concrete',s*.812),-9.2,9.)
    z=track('block',BLOCK[(k+2)%4],.641,.738*s,84.,13900.,.001,.167)
    layer(x,.001,z,-5.7,18.)
    z=track('block',BLOCK[(k+3)%4],.53,1.149*s,161.,12100.,.002,.087)
    layer(x,.074,z,-9.6)
    y=track('drag',DRAG[k%7],.473,s*1.022,199.,9110.,.019,.191)
    layer(x,.058,envelope(y,.019,.027,.175),-12.1,29.)
    layer(x,.003,gas(r,.226,242.*s,.026,-2.1,.78),-7.)
    layer(x,.007,mass(r,107.*s,.263,1.616),-6.8)
    layer(x,.003,track('tumble',TUMBLE[k%4],.28,.523*s,131.,13900.,.0009,.081),-9.)
    for j in range(4):
        t=r.uniform(.015,.061)+.039*j**1.41
        m=s*r.uniform(.448,1.143)
        n=track('tumble',TUMBLE[(k+j)%4],.263,m,112.,8640.,.002,.087)
        layer(x,t,n,-9.6-j*1.21,13.)
        layer(x,t+.004,dull(r,236.*m,.018,.69),-9.8-j*1.89)
        layer(x,t+.021,gas(r,.137,449.*m,.008,1.1,.91),-15.-1.4*j)
    layer(x,.013,roll(r,.663,.117,188.*s),-10.1)
    layer(x,.008,shards(r,.386),-12.4,8.)
    layer(x,.041,grit(r,k,seconds*.814,s),-17.4)
    layer(x,.066,rain(r,seconds*.914,'stone',84,s,True),-15.5,8.)
    y=track('rocks',STONE[(k+3)%7],seconds*.723,s*.449,179.,12400.,.017,.087)
    layer(x,.109,envelope(y,.029,.037,seconds*.219),-13.,31.)
    return fade(x,.00011,.13)

def glass(r,k,seconds=1.358,tone=1.):
    x=blank(seconds)
    s=tone*r.uniform(.96,1.051)
    # Short primary crack, a much wider sheet fracture, then falling slivers.
    y=track('glass',.3351,.38,s*(.971,.845,1.119)[k%3],181.,17100.,.00032,.115)
    layer(x,.0,y,-5.7,6.)
    layer(x,.002,plate(r,751.*s,.029,.158,True),-9.1,9.)
    layer(x,.006,dull(r,358.,.007,.784),-10.8,9.)
    offset=(.0256,.5023,.0318)[k%3]
    y=track('pane',offset,.673,s*(1.106,.821,.913)[k%3],194.,16800.,.002,.178)
    y=envelope(y,.001,.031,.176,.92)
    layer(x,.005,eq(y,(2830.,-1.6,.89),(12230.,-1.9,.61)),-5.3)
    layer(x,.018,shards(r,.474,True),-10.,8.)
    layer(x,.042,rain(r,seconds*.84,'glass',144,s,True),-9.8,8.)
    layer(x,.022,mist(r,.531,970.,7360.,.011,.03,.105,2.64),-12.7)
    # Several separate floor strikes occur in a falling wave.
    for i in range(4):
        t=(.079,.246,.451,.676)[i]*r.uniform(.827,1.197)
        z=track('chime',CHIME[(k*3+i)%9],.493,r.uniform(.659,1.118)*s,1090.,16200.,.002,.108)
        layer(x,t,z,-11.4-i*1.49,8.)
        if i==1:
            layer(x,t+.033,track('pane',.504,.407,.712*s,371.,13200.,.013,.177),-13.)
    layer(x,.284,rain(r,seconds*.679,'glass',53,s*1.073),-18.2,8.)
    return fade(eq(x,(4100.,-1.4,.74),(7180.,-1.8,.86)),.00011,.183)

def timber(r,k,seconds=1.312,tone=1.):
    x=blank(seconds)
    s=tone*r.uniform(.94,1.066)
    y=track('pine',(1.784,2.49,3.422)[k%3],.612,s*.783,109.,14800.,.002,.139)
    layer(x,.001,envelope(y,.001,.087,.164),-7.1)
    layer(x,.002,splinter(r,.169,212.*s,.024),-9.3)
    y=track('ply',20.618+k*.024,.577,s*(.791,.986,.861)[k%3],175.,15300.,.002,.138)
    layer(x,.001,y,-5.9,13.)
    layer(x,.003,mass(r,133.*s,.166,1.27),-8.6)
    for i in range(5):
        a=.001 if i==0 else .009*i**1.809+r.uniform(.001,.017)
        q=(k*3+i)%len(PLY)
        p=s*r.uniform(.539,1.051)
        z=track('ply',PLY[q],.241,p,162.,15800.,.00061,.084)
        z=eq(z,(1060.,1.6,.73),(4100.,-1.2,.98))
        layer(x,a,z,-7.3-i*1.013,8.)
        layer(x,a+.002,dull(r,274.*p,.0096,.46),-9.3-i*1.31,9.)
        layer(x,a+.008,modes(r,.117,[198.*p,548.*p,1097.*p],.018,.116),-12.1-i*1.389)
    z=track('pine',3.261,seconds*.763,.941*s,113.,13600.,.071,.223)
    layer(x,.132,z,-7.3)
    layer(x,.086,rain(r,seconds*.84,'chip',31,s,True),-18.7,11.)
    layer(x,.135,mist(r,.744,420.,2720.,.038,.081,.173,2.66),-17.8)
    layer(x,.246,track('rocks',STONE[k%7],.736,.921*s,451.,11900.,.047,.286),-17.5)
    return fade(eq(x,(246.,2.34,.73),(739.,1.16,.83),(3960.,-1.42,.84),(9540.,-2.7,.74)),.00019,.143)

def flex(r,seconds,tone):
    # Small irregular shifts in resonance accompany tearing sheet metal.
    t=clock(seconds)
    z=t/seconds
    x=t*0.
    slope=1.04-.293*ease(z,.08,.54)+.132*ease(z,.42,.71)-.143*ease(z,.76,1.)
    slope+=grain(r,seconds,4.,32.,2)*.018
    base=tone*r.uniform(246.,396.)
    for j,f in enumerate((1.,1.47,2.32,3.74,4.83,6.91)):
        phase=np.cumsum(slope+grain(r,seconds,22.,191.)*.017)*(f*base*tau/RATE)
        q=grain(r,seconds,2.,18.,2)*np.sin(phase)+.35*np.cos(phase)
        q*=amp(-.81*j)*drift(r,seconds,37.,2.664)
        x+=q
    x*=ease(z,0.,.18)*ease(z,1.,.416)*drift(r,seconds,14.,2.)
    return fade(x,.002,.048)

def metal(r,k,seconds=1.617,tone=1.):
    x=blank(seconds)
    s=tone*r.uniform(.961,1.058)
    y=track('sheet',SHEET[k%3],.894,.715*s,85.,14600.,.001,.167)
    layer(x,.001,envelope(y,.001,.081,.218),-6.2,14.)
    layer(x,.002,plate(r,192.*s,.094,.341),-8.7)
    layer(x,.005,mass(r,114.*s,.227,1.571),-7.6)
    layer(x,.023,flex(r,.386,s),-14.5)
    y=track('creak',CREAK[(k+3)%8],.567,.63*s,189.,9200.,.012,.133)
    layer(x,.026,y,-9.4,28.)
    y=track('creak',CREAK[(k+6)%8],.446,.431*s,237.,10300.,.018,.143)
    layer(x,.141,y,-13.1,33.)
    for j in range(3):
        at=(.024,.164,.433)[j]*r.uniform(.832,1.184)
        z=track('scrap',SCRAP[(k*2+j)%6],.779,.729*s*r.uniform(.891,1.284),142.,14600.,.002,.167)
        z=envelope(z,.002,.039,.249,.916)
        layer(x,at,z,-8.4-j*1.72)
        layer(x,at+.013,plate(r,r.uniform(157.,398.)*s,.087,.424),-10.4-j*1.47)
        layer(x,at+.021,dull(r,214.*s,.012,.63),-10.8-j*1.92)
    layer(x,.049,rain(r,seconds*.843,'iron',65,s,True),-16.7)
    layer(x,.378,track('sheet',SHEET[(k+2)%3]+.28,.754,s*.837,337.,11200.,.037,.376),-15.)
    return fade(eq(x,(3270.,-1.9,.83),(8690.,-1.3,.81)),.00019,.217)

def earth(r,k,seconds=1.184,tone=1.):
    x=blank(seconds)
    s=tone*r.uniform(.94,1.07)
    layer(x,.001,grit(r,k,seconds*.876,s),-10.7)
    z=track('drag',DRAG[(k+3)%7],.434,s*1.161,91.,11700.,.004,.157)
    layer(x,.006,envelope(z,.021,.034,.116),-7.4,31.)
    layer(x,.004,gas(r,.289,231.*s,.031,-.63,.843),-6.)
    layer(x,.013,mass(r,103.*s,.257,1.333),-9.6)
    layer(x,.008,stipple(r,.206,136,(684.,11300.),.0021),-10.3,8.)
    layer(x,.024,mist(r,.488,379.,4700.,.008,.023,.127,2.412),-9.4)
    y=track('soil',SOIL[k+2],.619,.733*s,873.,13600.,.001,.189)
    layer(x,.017,envelope(y,.009,.041,.148),-10.5)
    layer(x,.086,rain(r,seconds*.875,'soil',78,s,True),-14.7)
    layer(x,.134,rain(r,seconds*.741,'stone',29,s),-17.4)
    layer(x,.152,track('tumble',TUMBLE[k]+.107,.436,s*.971,287.,7180.,.013,.134),-13.7)
    return fade(eq(x,(197.,2.6,.83),(627.,1.4,.74),(4170.,-2.1,.81),(8700.,-3.7,.73)),.00047,.148)

# Three lengths per material keep a ricochet of broken pieces from settling in lockstep.
DETAIL={
    'Stone':(masonry,(1.338,1.461,1.297),-15.72,51.,14800.),
    'Glass':(glass,(1.576,1.398,1.429),-16.7,117.,16400.),
    'Steel':(metal,(1.741,1.528,1.672),-16.1,54.,14700.),
    'Wood':(timber,(1.261,1.39,1.316),-15.85,59.,15100.),
    'Earth':(earth,(1.093,1.211,1.154),-16.36,51.,13200.)}

def detail(name,k):
    key='D'+name+str(k)
    r=random(key)
    action,length,level,low,high=DETAIL[name]
    x=action(r,k,length[k],(.979,1.062,.935)[k])
    x=microspace(x,r,-16.3,1.24)
    layer(x,.0,terrain(r,x,length[k],.811),-23.9,37.)
    return master(key,x,level,-3.3,low,high,.00013,.126,.566)

if __name__=='__main__':
    for name in DETAIL:
        for i in range(3):detail(name,i)
