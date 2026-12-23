"""Small site generators, ventilation and a pneumatic compressor release."""
from stage import *

GRID=9.84
VENT=11.12
VENTING=(1.714,2.127)

def grid():
    key='PGrid'
    r=random(key)
    t=clock(GRID)
    x=blank(GRID)
    # The field recording has a strong 100 Hz fundamental. Thin the narrow
    # harmonics slightly so other machinery and footsteps remain legible.
    station=cycle('sub',2.144,GRID,1.,45.,9430.,.61)
    station=cycle_eq(station,(100.,-1.6,13.),(299.,-.8,16.),(699.,-.6,9.))
    mix(x,station,1.3)
    # Transformer enclosure driven by the same pulse. Isolate small rattles
    # on stressed seams. The thin top plate is intermittently excited.
    phase=swept(100.+.0107*variation(r,GRID,1.3)+.0016*variation(r,GRID,3.8),r)
    phase+=.011*variation(r,GRID,2.96)
    stress=ease(variation(r,GRID,.63),-.114,1.331)
    buzz=cyc_noise(r,GRID,370.,4030.,2)
    buzz*=ease(np.cos(phase+.191),.423,.841)*(.37+.64*stress)
    mix(x,buzz,-25.9)
    for k,g in ((2,-22.1),(3,-27.3),(5,-26.4),(7,-25.1),(9,-28.3)):
        a=np.sin(phase*k+r.uniform(-pi,pi))*(.87+.16*stress)
        mix(x,a*flutter(r,GRID,.76,.345),g-2.7)
    for f,q,dbv in ((134.,5.,-12.7),(287.,13.4,-13.4),(521.,16.,-16.5),(970.,18.1,-19.)):
        mix(x,resonant(buzz,f,q,True),dbv-8.8)
    sweep=wind(r,GRID,137.,1130.,1.4,.74)
    mix(x,sweep,-17.3)
    mix(x,wind(r,GRID,2110.,5770.,1.7,.861),-28.7)
    for at in (1.237,4.677,5.319,7.467):
        arc=shaped(r,.381,1810.,8630.,.019,.089,.056,3.8,132.)
        wrapped(x,arc,at,r.uniform(-25.8,-22.9))
    x=.17*unit(x)+.83*unit(station)
    return ambience(key,x,-21.6,-4.88,46.,11200.,1.14)

def vent():
    key='PVent'
    r=random(key)
    t=clock(VENT)
    x=blank(VENT)
    # A distant smaller extractor behind the nearer fan. Its asynchronous
    # phase and bearing roughness make the duct sound subtly unsettled.
    motor=cycle('fan',3.607,VENT,.799,51.,8430.,.841)
    motor=cycle_eq(motor,(326.,-4.3,4.),(1301.,-5.8,5.),(977.,-2.7,4.))
    mix(x,motor,-2.1)
    mix(x,cycle('fan',16.031,VENT,.596,163.,4690.,.678),-11.3)
    flow=wind(r,VENT,71.,893.,1.67,.577)
    pitch=28.74+.116*variation(r,VENT,.653)+.0311*variation(r,VENT,5.76)
    phase=swept(pitch,r)
    cav=.19*np.sin(phase)+.061*np.sin(phase*7.+.314)
    mix(x,flow*(1.+cav),-4.7)
    mix(x,wind(r,VENT,829.,3570.,3.1,.96)*(1.-cav),-12.6)
    mix(x,wind(r,VENT,2920.,6670.,1.76,.883),-20.4)
    for f,q,dbv in ((114.,7.,-9.2),(227.,5.3,-9.6),(439.,7.1,-13.4)):
        mix(x,resonant(flow,f,q,True),dbv)
    rub=cyc_noise(r,VENT,221.,3670.,2)*ease(np.sin(phase+.231),.67,.89)
    mix(x,rub*flutter(r,VENT,.721,1.92),-18.2)
    x=space(x,r,'hall',-13.6,.89,True)
    return ambience(key,x,-20.44,-4.73,52.,11600.,1.26)

def valve(k):
    key='PValve'+str(k)
    r=random(key)
    s=VENTING[k]
    x=blank(s)
    t=clock(s)
    start=(.112,.156)[k]
    hold=(.213,.603)[k]
    end=(.967,1.276)[k]
    # The utility vents softly. Rounded pawl noise and a pair of quieter
    # closing contacts keep it well below the transients of a firearm.
    for j,(at,g) in enumerate(((start-.044,-18.6),(start,-16.2),(end,-18.1),(end+.059,-21.7))):
        y=modes(r,.187,[(371.,0.,1.),(771.,-3.1,.83),(1861.,-7.9,.51),(3247.,-9.8,.41)],.027,.073,.0014)
        y+=shaped(r,.187,373.,6470.,.0017,.003,.013)*.523
        layer(x,at,y,g)
    # Expanding turbulent jet passes the bores of two pipe resonators.
    q=shaped(r,s,470.,1830.,.046,.102,.456)
    rise=ease(t,start,start+.071)
    e=rise*np.exp(-np.maximum(.0,t-hold)/(.294+.047*k))
    e*=ease(t,end+.094,end-.099)
    e*=drift(r,s,14.7,.571)
    y=(.53*grain(r,s,762.,2190.)+.78*grain(r,s,1910.,5310.)+.41*grain(r,s,4540.,9840.))*e
    y+=.24*grain(r,s,142.,599.)*e
    for i,f in enumerate((367.,658.,1579.,2661.)):
        y+=resonant(y,f*(1.+.147*k),11.)*(.101-.017*i)
    layer(x,.0,y,-8.4,47.)
    # Use only the clean pressure decay after the over-level recording head.
    at=(.556,.712)[k]
    z=local('jet',at,2.4-at)
    assert peak(z)<.948
    release=track('jet',at,1.298+.22*k,.91-.12*k,711.,14900.,.023,.35)
    layer(x,start+.024,release,-5.7,47.)
    layer(x,start,q,-17.4,47.)
    layer(x,start+.053,shaped(r,.97,209.,1430.,.086,.16,.29),-17.8)
    layer(x,end-.079,shaped(r,.318,441.,5180.,.021,.063,.079),-16.8)
    x=space(x,r,'yard',-14.9,1.22)
    return master(key,x,-17.4,-4.6,94.,11900.,.002,.097,.159)

def build():
    grid()
    vent()
    for k in range(2):valve(k)

if __name__=='__main__':build()
