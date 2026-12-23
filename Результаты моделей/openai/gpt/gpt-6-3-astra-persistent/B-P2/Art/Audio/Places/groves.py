"""Small pockets of day insects, reeds, night frogs and two owl calls."""
from stage import *

HEAT=14.843
MARSH=12.749
CALLS=(3.32,3.376)

def reed_wind(r,s,sway):
    # Distant leaves move as a single body. Thin stems flicker faster and
    # at slightly different times as the wind travels across the stand.
    x=blank(s)
    mix(x,wind(r,s,144.,623.,1.41,1.016),-1.6)
    mix(x,wind(r,s,533.,1760.,4.11,1.14),-4.1)
    mix(x,wind(r,s,1860.,4770.,8.041,2.13)*flutter(r,s,38.,1.44),-7.7)
    mix(x,wind(r,s,4327.,6120.,12.873,2.74)*flutter(r,s,79.,1.132),-12.1)
    x*=amp(sway*2.114)
    for k in range(13):
        at=r.uniform(0.,s)
        y=shaped(r,r.uniform(.36,.743),2123.,9230.,.077,.091,r.uniform(.106,.218),3.29,64.)
        wrapped(x,y,at,r.uniform(-17.4,-12.3))
    return x

def pulse(r,s,frequency,rate):
    # One near, irregularly gated rasp. The narrow, bright component has
    # slight vibrato while the broader sound follows the same rhythm.
    v=variation(r,s,1.76)
    phase=swept(rate*(1.+.014*v+.011*variation(r,s,9.7)),r)
    gate=.15+.85*ease(np.cos(phase+.316*np.sin(phase)),-.85,.44)
    carrier=swept(frequency*(1.+.0026*v+.014*variation(r,s,33.)),r)
    rasp=.37*np.sin(carrier)+.63*cyc_noise(r,s,.92*frequency,1.071*frequency,6)
    rasp+=.223*cyc_noise(r,s,1.62*frequency,2.01*frequency,6)
    mask=ease(variation(r,s,.64),-.691,.98)
    return gate*rasp*mask*flutter(r,s,14.4,1.356)

def grove():
    key='PHeat'
    r=random(key)
    x=blank(HEAT)
    sway=variation(r,HEAT,.56)
    # Isolate the insect bands before slowing two distant layers. This
    # rejects the unrelated low distant activity in the field recording.
    for i,(start,rate,gain) in enumerate(((1.056,.931,-6.7),(16.104,.811,-7.4),(5.391,.672,-10.9))):
        y=cycle('korcula',start,HEAT,rate,3540./rate,10400.,.512+.17*i,8)
        y*=flutter(r,HEAT,.79+.046*i,2.621)
        y*=amp(.881*np.roll(sway,count(.388*i)))
        mix(x,y,gain)
    # A single closer chirring insect. Keep the silences between pulses
    # instead of filling the space above the more distant chorus.
    song=cycle('insect',1.117,HEAT,.691,6410.,13950.,.687,7)
    song=steady(song,2.961,.298)*flutter(r,HEAT,.563,2.14)
    mix(x,song,-6.8)
    mix(x,pulse(r,HEAT,3766.,68.4),-11.3)
    mix(x,pulse(r,HEAT,2998.,52.7),-15.1)
    mix(x,reed_wind(r,HEAT,sway),-5.8)
    # A softer response from the canopy breaks up the high band at range.
    x=space(x,r,'grove',-16.4,.84,True)
    x=cycle_eq(x,(4130.,-1.74,2.1),(2860.,-1.43,2.73))
    return ambience(key,x,-21.7,-5.34,121.,11000.,2.14)

def marsh():
    key='PMarsh'
    r=random(key)
    x=blank(MARSH)
    sway=variation(r,MARSH,.64)
    # Isolate the frog chorus. The two cuts avoid the quiet gap between calls.
    for i,(at,pitch,dbv) in enumerate(((15.137,.986,-6.8),(.384,.709,-9.6))):
        frog=cycle('ranas',at,MARSH,pitch,1866./pitch,11200.,.649,5)
        frog=steady(frog,3.54,.114)*flutter(r,MARSH,.34,1.71)
        mix(x,frog,dbv)
    tucked=cycle('ranas',14.213,MARSH,.466,2430.,12900.,.923,5)
    mix(x,tucked,-13.7)
    # Quieter low calls from outside the nearest reeds. Only isolated
    # croaks from three clean windows are included.
    for at,src,d,pitch,g in ((.179,128.411,.91,.957,-3.3),(2.503,130.438,.934,1.083,-5.7),
                             (5.844,142.438,1.021,.916,-4.7),(7.221,144.702,1.04,1.044,-6.1),
                             (10.736,87.624,.991,.948,-3.4)):
        call=track('marsh',src,d,pitch,879.,4280.,.109,.192)
        wrapped(x,call,at,g,91.)
    mix(x,reed_wind(r,MARSH,sway),-8.3)
    lap=cycle('lap',70.312,MARSH,.814,204.,6910.,.824)
    mix(x,steady(lap,3.14),-9.2)
    mix(x,wind(r,MARSH,99.,298.,1.06,1.431),-9.3)
    mix(x,pulse(r,MARSH,3841.,24.72),-21.)
    x=space(x,r,'grove',-15.3,1.124,True)
    return ambience(key,x,-21.1,-4.73,104.,12400.,2.26)

def owl(k):
    key='POwl'+str(k)
    r=random(key)
    s=CALLS[k]
    x=blank(s)
    if k==0:
        # Keep the natural pitch curve and the breath of night air around it.
        phrase=track('tawny',25.893,3.013,.998,217.,8660.,.039,.26)
        layer(x,.015,phrase,-6.2,67.)
    else:
        # A higher answering pair heard from a different part of the grove.
        phrase=track('owl2',.301,2.869,.978,609.,9170.,.017,.084)
        layer(x,.09,phrase,-7.2,52.)
    x=space(x,r,'grove',-13.1,1.34)
    return master(key,x,-19.8,-5.2,173.,6720.,.013,.187,.09)

def build():
    grove()
    marsh()
    for k in range(2):owl(k)

if __name__=='__main__':build()
