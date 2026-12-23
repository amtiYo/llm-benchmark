"""Close and distant high-energy effects. All pressure shapes are for sound design."""
from fractures import *
from transients import n_wave

@dataclass(frozen=True)
class Voice:
    lengths:tuple
    weight:float
    speed:float
    shoulder:float
    dust:float
    ringing:float
    pressure:float
    echo:float
    return_db:float
    scale:float
    master_db:float
    peak:float

VOICES={
    'Blast':Voice((2.567,2.411,2.702,2.489),1.04,.931,141.,-17.8,-19.2,-11.9,-17.8,-18.7,1.173,-9.6,-1.7),
    'Shell':Voice((3.693,3.456,3.871,3.574),1.53,.783,105.,-18.7,-20.3,-10.9,-15.6,-16.2,1.451,-9.3,-1.61),
    'Wreck':Voice((4.469,4.173,4.551),1.37,.822,114.,-19.4,-16.2,-11.5,-17.1,-18.3,1.326,-9.7,-1.76),
    'Water':Voice((3.134,3.357,3.208),1.44,.799, 92.,-24.7,-28.3,-10.1,-17.2,-18.1,1.278,-10.1,-1.93)}

def pressure(r,v,k):
    """Build the pressure front in layers, with an independently delayed
    ground path and a turbulent column carrying the lower midrange.
    """
    s=v.speed*r.uniform(.952,1.048)
    w=v.weight*r.uniform(.951,1.063)
    x=blank(1.433*w)
    # First wavefront. An asymmetric rarefaction follows the leading edge.
    primary=shock(r,.001374*w,.000049,.141)
    play(x,.000075,norm(primary),-.14)
    play(x,.000281,norm(shock(r,.000421*w,.000043,.354)),-6.8)
    play(x,.000737,norm(shock(r,.00231*w,.000087,.074)),-5.7)
    for j in range(8):
        at=.00029+r.exponential(.0042*w)
        play(x,at,n_wave(r,r.uniform(.000147,.000351)),r.uniform(-11.,-5.3)-131.*at)
    # Independent outdoor recordings provide different edges and shoulders.
    names=('fire','blast','eod','cannon')
    starts=(.000,.0045,.000,.1586)
    for j,(gain,low,hi,hold,life) in enumerate((
        (-8.4,91.,13300.,.002,.097),(-11.,55.,9170.,.014,.133),(-14.6,382.,14500.,.002,.043))):
        q=(k+j)%4
        at=.00017+j*r.uniform(.00021,.0031)
        if q==3 and j==2:starts=(*starts[:3],6.395)
        a=track(names[q],starts[q],min(.94,.539*w),s*r.uniform(.944,1.092),low,hi,.0001,.129)
        a=envelope(a,.00011,hold*w,life*w,.817)
        layer(x,at,a,gain,19.)
    layer(x,.00063,mist(r,.173*w,971.,11600.,.000279,.001,.012*w,1.36),-11.4,10.)
    layer(x,.0011,gas(r,.33*w,362.*s,.026*w,-1.61,.812),-10.9,19.)
    layer(x,.0024,mass(r,68.*s,.414*w,1.886*w),-8.7,24.)
    layer(x,.0069,mass(r,97.*s,.376*w,1.539*w),-11.9,21.)
    layer(x,.0091,gas(r,.664*w,v.shoulder,.052*w,-3.22,.888),-11.2,26.)
    layer(x,.0147,gas(r,.537*w,817.*s,.029*w,-3.71,.751),-14.8,27.)
    # Ground reflection and a rough, lossy surface return just after it.
    p=fade(color(x[:count(.073*w)],78.,6170.,2),.00009,.026)
    play(x,r.uniform(.0041,.0073),p,-10.2)
    play(x,r.uniform(.011,.019),color(p,103.,3110.),-15.1)
    # Low, slower waves through the ground and a diffuse upper layer.
    layer(x,.017,roll(r,1.1*w,.153*w,96.*s),v.pressure,45.)
    layer(x,.027,roll(r,.731*w,.099*w,297.*s),-15.8,26.)
    z=track('mine',(.416,1.322,2.414,3.046)[k%4],1.28*w,s*1.14,36.,469.,.009,.193)
    layer(x,.021,envelope(z,.013,.024,.191*w,.864),-16.2,47.)
    y=track('fire',.044,.866,s*1.04,266.,3940.,.019,.155)
    layer(x,.031,envelope(y,.012,.059,.168*w,.862),-15.6,31.)
    x=eq(x,(77.,1.98,.879),(171.,.87,.74),(392.,-1.6,.68),(1660.,1.41,.84),(4610.,.9,.84))
    # A pronounced front reads through the following weight. The low
    # pressure still reaches its maximum after the leading crack.
    t=np.arange(len(x))/RATE
    x*=amp(3.9*np.exp(-t/.0086)+2.4*np.exp(-t/.043)-1.4*ease(t,.045,.147))
    return setlevel(fade(x,.000041,.148),-7.9,26.)

def fragments(r,k,x,v):
    """A few distinct chips and weightier fragments emerge above the dust."""
    s=v.speed*r.uniform(.939,1.056)
    w=v.weight
    y=grit(r,k,1.093*w,s)
    layer(x,.047,y,v.dust,19.)
    y=rain(r,1.312*w,'stone',94,s,True)
    y=envelope(y,.013,.163,.53*w,.911)
    layer(x,.037,y,v.dust-3.1,11.)
    layer(x,.009,stipple(r,.263,133,(1370.,14500.),.00179),v.ringing+2.7,7.)
    for j in range(6):
        at=(.057+.071*j**1.25)*w*r.uniform(.831,1.184)
        z=track('tumble',TUMBLE[(k+j)%4],.178,r.uniform(.646,1.324),269.,13100.,.00046,.075)
        layer(x,at,z,v.dust-r.uniform(.7,3.8)-j*1.72,7.)
    for j in range(3):
        at=.013+r.exponential(.041)
        p=r.uniform(930.,2170.)*s
        y=plate(r,p,r.uniform(.019,.047),.22)
        layer(x,at,y,v.ringing-r.uniform(.0,4.)-j*1.7,6.)

def reflections(r,v,len_s,src):
    y=terrain(r,src,len_s,v.scale)
    z=vista(r,len_s,v.speed)
    out=blank(len_s)
    layer(out,.0,y,v.echo-1.6,35.)
    layer(out,.027,z,v.return_db-1.55,41.)
    low=roll(r,len_s-.097,.324*v.weight,91.*v.speed)
    layer(out,.084,low,v.return_db-2.7,64.)
    y=track('blast',.273,min(1.536/v.speed,len_s),v.speed,49.,2280.,.086,.226)
    layer(out,.091,envelope(y,.086,.091,.381*v.weight),v.return_db-3.4,38.)
    return fade(out,.001,min(len_s*.2,.36))

def close(name,k):
    key='D'+name+str(k)
    v=VOICES[name]
    r=random(key)
    seconds=v.lengths[k]
    x=blank(seconds)
    p=pressure(r,v,k)
    play(x,.0,p)
    x+=reflections(r,v,seconds,p)
    fragments(r,k,x,v)
    if name=='Shell':
        # The larger voice has a darker front, a pressure return from the
        # lower terrain and an extended shower of small aggregate.
        t=r.uniform(.066,.138)
        q=track('cannon',.174,1.968,v.speed*.839,36.,2210.,.013,.216)
        layer(x,t,envelope(q,.016,.026,.354,.829),-15.8,69.)
        layer(x,.036,mass(r,46.,.546,2.733),-13.2,42.)
        layer(x,.079,roll(r,1.943,.29,72.),-16.4,71.)
        layer(x,.316,grit(r,k+1,1.211,.787),-26.1,34.)
        x=eq(x,(63.,2.22,.78),(178.,1.1,.81),(651.,-.98,.86),(2930.,-.76,.97))
    else:
        x=eq(x,(137.,1.4,.74),(561.,1.18,.88),(3140.,.53,.71))
    return master(key,x,v.master_db,v.peak,32. if name=='Shell' else 36.,16780.,.000091,.173,.917)

def remote(k):
    key='DFar'+str(k)
    r=random(key)
    seconds=(3.287,3.132,2.964,3.398)[k]
    x=blank(seconds)
    v=VOICES['Shell' if k%2 else 'Blast']
    p=pressure(r,v,(k+1)%4)
    q=color(p,46.,2960. if k%2 else 3470.,3)
    q=eq(q,(81.,-1.37,.88),(512.,2.6,.746),(1670.,-2.34,.71))
    layer(x,.001,q,-7.3,26.)
    z=track('distant',.304,2.639,r.uniform(.724,1.093),42.,3750.,.0016,.331)
    layer(x,.0,z,-7.1,31.)
    a=track('factory',1.489,2.436,r.uniform(.781,1.074),62.,1410.,.013,.294)
    layer(x,.072,envelope(a,.017,.089,.415,.83),-17.7,66.)
    # Vary the open-air path and the crest of the delayed impact independently.
    y=track('cannon',(.157,6.392,.166,.183)[k],1.382,(1.076,.923,.811,.756)[k],97.,3080.,.002,.251)
    layer(x,(.001,.041,.018,.072)[k],envelope(y,.002,.013,.124,.74),(-9.,-13.,-11.,-12.4)[k],34.)
    layer(x,.03,terrain(r,q,seconds,(1.061,1.296,1.432,1.198)[k],True),(-17.1,-15.1,-16.3,-15.3)[k],53.)
    layer(x,.061,vista(r,seconds,v.speed,True),-17.4,61.)
    layer(x,.026,roll(r,2.641,.332*v.weight,101.*v.speed),-14.9,52.)
    layer(x,.175,mist(r,2.744,57.,296.,.087,.201,.507,1.9,19.),-18.3,96.)
    x=eq(x,(119.,1.29,.87),(348.,-.65,.77),(637.,1.12,.93))
    x*=amp(1.7*np.exp(-clock(seconds)/.076))
    return master(key,x,-12.47,-2.61,38.,(5070.,4320.,4790.,3890.)[k],.0017,.221,.64)

if __name__=='__main__':
    for i in range(4):
        close('Blast',i)
        close('Shell',i)
        remote(i)
