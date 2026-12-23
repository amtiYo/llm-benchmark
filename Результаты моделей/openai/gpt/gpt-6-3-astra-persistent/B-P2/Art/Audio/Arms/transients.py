"""Supersonic cracks, passing heavy rounds and fragmentation reports."""
from acoustics import *
from reports import MOTOR, CLOSE, RANGE, band
from impacts import shards, stone, glance

def n_wave(r,width):
    """Finite-rise N-shaped shock wave with an asymmetric trailing edge."""
    t=clock(.005)
    x=blank(.005)
    lead=.000074
    u=(t-lead)/width
    width2=r.uniform(.93,1.083)
    core=(1.-2.*u/width2+.039*np.sin(8.9*u))*ease(u,0.,.09)*ease(u,width2,width2-.076)
    x+=core
    # Short ground path and a turbulent wake scatter a second pressure front.
    play(x,r.uniform(.00048,.00147),core,r.uniform(-10.2,-6.8))
    air=band(r,.004,1160.,13600.,.00068,.00008)
    play(x,width,air,-14.8)
    return norm(color(x,91.,15500.,2))

def fly(r,secs,dist,speed,body,clarity):
    """A moving, turbulent broadband source. Doppler comes from the travel-time curve.
    The input is band-limited before resampling.
    """
    t=clock(secs)
    u=t-dist/speed*.57
    d=np.sqrt(dist**2+u**2*speed**2)
    vr=u*speed*speed/d
    advance=1./(1.+vr/343.)
    index=np.cumsum(advance)
    needed=(index[-1]+8.)/RATE
    air=grain(r,needed,body,body*3.,2)
    air+=clarity*grain(r,needed,body*2.35,min(8200.,body*6.8),2)
    x=np.interp(index,np.arange(len(air)),air)
    x*=dist/d*drift(r,secs,71.,1.24)
    return setlevel(fade(x,min(.003,secs*.02),secs*.3),-6.,7.)

def snap(i):
    key='GSnap'+str(i)
    r=random(key)
    width=(.000287,.000246,.000379,.000308,.000209,.000413)[i]
    length=(.278,.328,.318,.293,.251,.357)[i]
    x=blank(length)
    front=n_wave(r,width)
    play(x,.00018,front)
    play(x,.00083,setlevel(band(r,.041,798.,7160.,.00311,.00034),-14.4,4.))
    play(x,.00042,norm(shock(r,.000391)), -4.7)
    play(x,.00041,gas(r,.067,627.,.0028,-2.4,.719),-12.6)
    # A dirt or hard-surface reflection, later than the pressure front.
    play(x,r.uniform(.0019,.0049),-color(front,207.,8650.),-4.9)
    wake=fly(r,.151,r.uniform(1.38,2.13),r.uniform(192.,263.),r.uniform(836.,1330.),.65)
    play(x,.0017,wake,-9.6 if i%2 else -12.1)
    play(x,.004,fly(r,.131,1.75,179.,507.,.43),-16.2)
    if i in (1,5):
        scrap=glance(r,.094,high=False)
        play(x,.017,scrap,-21.5)
    x=eq(x,(2890.,-1.6,.89),(6170.,.93,1.13),(10900.,-1.4,.83))
    wet=resound(x,r,length,-29.4,.741,.69)
    export(key,x+wet,-3.3,-14.3,124.,.47,end=.037)

def whiz(i):
    key='GWhiz'+str(i)
    r=random(key)
    length=(.455,.531,.476)[i]
    x=blank(length)
    dv=r.uniform(2.84,4.43)
    speed=r.uniform(167.,207.)
    play(x,.001,fly(r,.305,dv,speed,562.,.93))
    play(x,.004,fly(r,.296,dv*1.14,speed*.873,173.,.38),-.71)
    play(x,.00024,norm(shock(r,.00068)), -1.6)
    play(x,.001,band(r,.117,1870.,6730.,.017,.0007),-13.6)
    trail=take('rocket',MOTOR[i][1]+.163,.321,1.37,210.,5180.,.014,.089)
    t=np.arange(len(trail))/RATE
    trail*=np.exp(-t/.053)
    play(x,.017,setlevel(trail,-12.7))
    play(x,.034,setlevel(roll(r,.335,.078,118.),-16.3,21.))
    wet=resound(x,r,length,-24.,.82,.91)
    export(key,x+wet,-3.,-12.7,51.,.56,end=.052)

def frag(i):
    key='GFrag'+str(i)
    r=random(key)
    speed=r.uniform(.921,1.047)
    seconds=1.872+r.uniform(-.056,.059)
    x=blank(seconds)
    # The short, hard pressure front precedes a bolus of lower-frequency energy.
    play(x,.00013,norm(shock(r,.001061,.000052)),-1.7)
    press=take('boom',.00398,1.34,speed,52.,6270.,.00016,.27)
    t=np.arange(len(press))/RATE
    press*=.181+.819*np.exp(-t/.112)
    play(x,.00031,setlevel(press,-15.9))
    play(x,.00049,setlevel(take('close',CLOSE[i*3],.127,.784*speed,364.,12100.,.00013,.047),-13.45))
    play(x,.00071,setlevel(band(r,.172,822.,11300.,.017,.00039),-15.6))
    play(x,.0037,setlevel(mass(r,69.,.36,1.66),-12.4))
    play(x,.0127,setlevel(mass(r,91.,.323,1.43),-16.6))
    play(x,.0179,setlevel(roll(r,.763,.114,122.),-17.5,26.))
    play(x,.0091,setlevel(roll(r,.551,.096,382.),-18.7,26.))
    wave=take('field',.601,1.06,speed,122.,4310.,.00047,.194)
    wave*=np.exp(-np.arange(len(wave))/(RATE*.135))
    play(x,.002,setlevel(wave,-18.9))
    x=eq(x,(81.,1.5,.9),(276.,-.9,.79),(1960.,1.14,.91),(4210.,.8,.74))
    x=setlevel(x,-8.7)
    y=resound(x,r,seconds,-23.9,1.21,1.36)
    field=take('range',RANGE[i+1]+.053,1.54,.668*speed,130.,6120.,.044,.194)
    play(y,.073,setlevel(field,-29.1,29.))
    low=roll(r,1.544,.264,97.)
    play(y,.079,setlevel(low,-28.,57.))
    # Individual fragments, debris and a thin metallic scattering layer.
    grit=stipple(r,.263,106,(837.,10100.),.0017)
    play(y,.014,setlevel(grit,-20.4,6.))
    play(y,.018,shards(r,.476),-15.1)
    play(y,.058,stone(r,'Soil',.91*speed),-18.6)
    for k in range(13):
        at=.006+r.exponential(.044)
        level=r.uniform(-18.,-10.9)-38.*at
        play(y,at,n_wave(r,r.uniform(.00012,.00023)),level)
    play(y,r.uniform(.029,.049),glance(r,.181),-18.)
    export(key,x+y,-1.46,-8.7,31.,.924,end=.177)

def build():
    for i in range(6):snap(i)
    for i in range(3):whiz(i);frag(i)
    print('Rendered 9 passing rounds and 3 fragmentation blasts',flush=True)

if __name__=='__main__':build()
