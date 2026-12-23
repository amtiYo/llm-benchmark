"""Near-surface swimming, exertion and open-water entries. Silent offline render."""
from stage import *
from breath import airy, SLOW, FAST

KICKS=(.472,.451,.509,.489)
AIR=(.967,1.093,.924)
ENTRIES=(.954,1.073,1.428,1.536)
def events():
    for k,s in enumerate(KICKS):yield 'FKick'+str(k),s,.22,'kick'
    for k,s in enumerate(AIR):yield 'FSwimAir'+str(k),s,.17,'swimmer breath'
    for k,s in enumerate(ENTRIES):yield 'FPlunge'+str(k),s,.38 if k<2 else .54,'water entry'

def water(name,start,seconds,pitch,low,high,attack,tail):
    # Skip a few over-level samples at the head of the original dives.
    z=local(name,start,seconds*pitch+.011)
    assert peak(z)<.992,(name,start,peak(z))
    assert name!='jump' or start+seconds*pitch<2.32
    return track(name,start,seconds,pitch,low,high,attack,tail)

def beads(r,seconds,n,minimum,maximum):
    """Clusters of droplets enter. Each decaying air pocket rings slightly upward."""
    x=blank(seconds)
    for i in range(n):
        pos=r.uniform(.0,1.)**1.45
        at=.004+(seconds-.054)*pos
        f=np.exp(r.uniform(np.log(minimum),np.log(maximum)))
        t=clock(.049)
        life=(.0014+4.8/f)*r.uniform(.69,1.26)
        phase=tau*f*(t+r.uniform(.0015,.0029)*(np.exp(-t/.013)-1.))
        y=np.sin(phase+r.uniform(-.35,.35))*np.exp(-t/life)
        y+=r.normal(0.,.26,len(t))*np.exp(-t/.00084)
        play(x,at,fade(y,.00016,.009),r.uniform(-12.,0.)-12.*pos)
    return color(x,78.,12900.)

def kick(k):
    key='FKick'+str(k)
    r=random(key)
    seconds=KICKS[k]
    x=blank(seconds)
    # First heel sweeps down. The trailing one follows closer to the surface.
    s=(.903,.944,.916,.961)[k]
    layer(x,.0,water('entry',(33.479,19.233,29.968,28.048)[k],.341,s,114.,12800.,.004,.131),-6.1)
    layer(x,.004,water('lake',(13.749,23.741,27.113,33.354)[k],.282,s*1.013,152.,13900.,.003,.094),-8.6)
    layer(x,.006,gas(r,.276,139.,.077,-1.1,.879),-14.9)
    layer(x,.013,take('water',(3.189,6.311,2.973,4.092)[k],.389,1.109*s,152.,12250.,.014,.126),-5.8)
    layer(x,.012,beads(r,.219,72,640.,3850.),-19.)
    layer(x,.021,sleeve(r,.193,.698,.23),-19.4)
    layer(x,.048,borrow('Destruction','bubble',(2.67,4.118,10.289,14.671)[k],.338,s,115.,1920.,.018,.162),-12.8)
    if k==3:
        layer(x,.038,water('entry',4.087,.327,1.076,239.,14100.,.008,.119),-6.7)
    t=(.152,.184,.131,.165)[k]
    layer(x,t,water('lake',(15.734,21.831,28.211,30.341)[k],.251,1.167*s,286.,12800.,.009,.122),-11.9)
    layer(x,t+.009,rinse(r,.244),-15.5)
    layer(x,t+.022,water('entry',(14.831,25.927,30.522,34.019)[k],.282,1.291*s,441.,12800.,.013,.15),-11.1)
    layer(x,t+.069,beads(r,.259,33,1110.,5280.),-19.2)
    return master(key,microspace(x,r,-23.4),-16.0,-3.15,61.,13900.,.001,.076,.29)

def swim_air(k):
    key='FSwimAir'+str(k)
    r=random(key)
    seconds=AIR[k]
    x=blank(seconds)
    # Quick breath to one side. The longer exhale is progressively covered
    # by the surface until just the gurgle of escaping air is audible.
    rate=(1.017,.933,1.066)[k]
    h=(.343,.388,.297)[k]
    layer(x,.0,water('lake',(22.698,25.688,19.884)[k],.166,1.173*rate,541.,11620.,.007,.086),-20.2)
    layer(x,.015,track('breath',FAST[k+1][0],.248,.906*rate,157.,12630.,.014,.057),-6.7,31.)
    layer(x,.02,track('breath',SLOW[2-k][0]+.018,h-.041,1.273*rate,129.,10260.,.023,.098),-9.9,31.)
    layer(x,.049,airy(r,h-.046,1.184*rate,.177),-15.3)
    layer(x,h-.087,beads(r,.148,12,1750.,5140.),-23.7)
    release=seconds-h
    y=track('breath',SLOW[k+1][1]+.017,release,.919*rate,107.,12300.,.018,.107)
    y+=airy(r,release,.808,.13)*rms(y)*.29
    z=clock(release)/release
    cover=ease(z,.096,.686)
    y=y*(1.-cover)+.7*color(y,165.,974.,2)*cover
    layer(x,h,y,-7.2,31.)
    layer(x,h+.014,track('breath',FAST[2-k][1],.275,.826*rate,147.,8320.,.031,.126),-14.2)
    layer(x,h+.057,borrow('Destruction','bubble',(6.47,11.51,16.23)[k],release-.091,1.119*rate,127.,2750.,.114,.131),-12.5)
    layer(x,h+.073,beads(r,release-.114,117,470.,2390.),-16.9)
    layer(x,h+.188,water('entry',(15.633,30.572,28.719)[k],release-.205,1.052*rate,440.,7580.,.046,.129),-16.1)
    x=eq(x,(392.,-.84,.93),(1260.,-1.42,.97),(3400.,1.43,.79))
    return master(key,microspace(x,r,-28.),-17.8,-3.97,96.,12800.,.0028,.077,.21)

def plunge(k):
    key='FPlunge'+str(k)
    r=random(key)
    seconds=ENTRIES[k]
    hard=k>=2
    x=blank(seconds)
    s=(1.087,1.033,.822,.801)[k]
    # The first short surface slap precedes the broad pressure and spray.
    first=(('entry',4.118),('entry',5.188),('jump',.338),('entry',4.122))[k]
    layer(x,.0,water(*first,.417,s,98.,15400.,.003,.104),-7.7 if k!=3 else -10.6)
    layer(x,.0,water('lake',(23.754,33.347,15.731,28.215)[k],.289,s*.942,145.,13400.,.002,.132),-10.8)
    layer(x,.002,rinse(r,.304),-11.5)
    layer(x,.003,gas(r,.29,121. if hard else 167.,.062 if hard else .047,-2.5,.804),-11.9 if hard else -15.1)
    layer(x,.013,water('entry',(1.29,1.129,.814,1.342)[k],.44 if not hard else .717,s,62.,14820.,.011,.204),-7.5 if k!=3 else -6.)
    layer(x,.023,water('jump',(1.271,.088,.093,1.223)[k],.598 if not hard else .888,s,228.,13980.,.009,.199),-9.4)
    layer(x,.014,take('water',(3.249,2.403,3.664,2.889)[k],.632,1.193*s,191.,12350.,.011,.209),-7.5)
    if k==3:
        layer(x,.036,water('entry',19.213,.664,.881,117.,13300.,.027,.276),-6.1)
        layer(x,.061,water('lake',27.013,.598,1.047,103.,11137.,.023,.224),-8.4)
    layer(x,.055,beads(r,.414,192,721.,5070.),-14.9)
    layer(x,.079,sleeve(r,.246,.634,.183),-17.1)
    layer(x,.071,gas(r,.446,85. if hard else 126.,.127,-.86,.79),-14.4)
    # Water sweeps across the ear. Large entries stay covered longer.
    sub=(.348,.422,.642,.752)[k]
    t=clock(seconds)
    cover=ease(t,.107,.214)*ease(t,sub+.149,sub-.044)
    x=x*(1.-cover*.809)+.907*color(x,46.,1360. if hard else 2170.,3)*cover
    y=borrow('Destruction','bubble',(1.723,4.745,10.003,14.593)[k],sub+.29,s*.874,56.,2940.,.056,.265)
    layer(x,.065,y,-9.8 if hard else -12.1,31.)
    layer(x,.121,beads(r,sub+.083,149,312.,1950.),-15.4)
    # The broad returning sheet breaks into separated drops on the kit.
    a=water('entry',(33.253,14.183,29.892,28.014)[k],seconds-sub,s*1.12,179.,14500.,.047,.236)
    b=water('jump',(1.554,1.464,1.336,1.422)[k],seconds-sub,s,412.,13940.,.084,.296)
    layer(x,.069,take('water',(.198,.704,1.505,.963)[k],sub+.301,1.034*s,443.,10400.,.037,.122),-11.3)
    layer(x,sub-.025,a,-11.1 if hard else -11.9)
    layer(x,sub-.011,b,-12.3 if hard else -14.2)
    layer(x,sub+.023,beads(r,seconds-sub-.031,151,836.,6060.),-16.2)
    layer(x,sub+.126,water('lake',(36.633,30.962,27.131,13.645)[k],seconds-sub-.164,1.247*s,285.,10230.,.027,.192),-17.9)
    if k==3:
        # The last pocket of displaced water breaks over the shoulder.
        layer(x,1.021,water('entry',28.742,.463,1.092,314.,11200.,.074,.243),-9.6)
        layer(x,1.132,beads(r,.329,51,804.,3740.),-16.3)
    return master(key,microspace(x,r,-19.7),-13.6 if hard else -14.9,-2.62 if hard else -3.2,43.,15400.,.0009,.121,.46)

def build():
    for k in range(4):kick(k)
    for k in range(3):swim_air(k)
    for k in range(4):plunge(k)

if __name__=='__main__':build()
