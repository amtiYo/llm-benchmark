"""Looping load states for the Lancer, patrol RHIB and Jackal.
A pressure train and synchronized resonances carry the low octaves. Re-timed
field recordings provide real valves, gear buzz and exterior propeller wash.
"""
from console import *
from flight import shaft

IDLE={0:48.,1:60.,3:44.}
CYL={0:8,1:6,3:8}
PERIOD={0:8.,1:7.2,3:96./11.}

def piston(r,t,kind,full,hz,offset=0.,event_delta=0):
    """Cyclic pulse synthesis. Resolve cylinder imbalance, bank distances,
    shared governed RPM drift, narrow injection ticks and late exhaust heat.
    """
    s=duration(t)
    bank=CYL[kind]
    pulses=round(hz*s/bank)*bank+event_delta*bank
    steady_rpm=(.026 if full else .047)*variation(r,s,1.97,.29)
    ripple=(.0037 if full else .0089)*variation(r,s,12.,3.)
    rpm=pulses*t/s+offset+steady_rpm+ripple
    if kind==1:
        sides=np.array([1.,-1.,1.,-1.,1.,-1.])
        levels=np.array([1.,.72,.91,.84,1.04,.81])
        variance=.0121
        pipe=.033
    else:
        sides=np.array([1.,-1.,-1.,1.,-1.,1.,1.,-1.])
        levels=np.array([.88,1.06,.87,.96,.78,1.03,.82,.96])
        variance=.0129 if kind==0 else .024
        pipe=.041 if kind==0 else .063
    event=np.floor(rpm+.42).astype(int)
    index=event%bank
    order=event%pulses
    bank_dist=pipe*sides[index]
    jitter=r.normal(0.,variance,pulses)[order]
    power=levels[index]*(1.+r.normal(0.,.068 if full else .106,pulses)[order])
    k=rpm-event-bank_dist-jitter  # phase within the cylinder stroke, reused below
    # A primary pulse and reflected expansion follow the leading edge.
    width={0:.044,1:.064,3:.072}[kind]*(1.187 if full else 1.)
    combustion=np.exp(-(k/width)**2)-.483*np.exp(-((k-.166)/(width*1.53))**2)
    combustion+=.132*np.exp(-((k-.324)/(width*1.18))**2)
    combustion*=power
    # Tie the bank flutter and intake rasp to crank angle.
    crank=rpm*(tau/bank)
    form=.8*np.sin(2.*crank-.674)+.27*np.sin(3.*crank-.86)+.36*np.sin(4.*crank+.143)
    form+=.317*np.sin(5.*crank-.08)+.207*np.sin(9.*crank-1.83)
    body=cycle_color(combustion,27.,567. if full else 421.,2)
    body=cycle_eq(body,(hz,1.41,.84),(hz*2.08,1.27,1.89),(hz*3.1,-.77,1.17))
    body+=.226*np.std(body)*unit(cycle_color(form*flutter(r,s,12.4,.91),33.,270.,1))
    # Pressure transfer through unequal-length exhaust runners.
    for delay,gain in ((.00209,-8.71),(.00534,-10.8),(.00795,-14.13)):
        body+=np.roll(body,round(RATE*delay*{0:1.16,1:.68,3:.91}[kind]))*amp(gain)
    body=unit(body)
    # Keep a family of broad harmonics audible on small speakers, phase locked
    # to the same uneven firing order. Vary power on the period of a full cycle.
    rumble=blank(s)
    sweep=1.+.117*np.sin(.981+crank)+.139*np.sin(3.*crank-.84)
    for harmonic in range(1,11 if full else 15):
        amt=(.394 if kind==0 else .587)
        weight=(1.03/harmonic)**amt
        weight*=.846+.493*np.sin(harmonic*1.847+.79)
        steering=tau*harmonic*(rpm+.017*np.sin(3.*crank)+.0125*np.sin(crank))
        rumble+=np.sin(steering+r.uniform(-1.3,1.3))*weight*flutter(r,s,9.3,.98)
    growl=cycle_color(rumble*sweep,64.,1490. if full else 852.,2)
    body=unit(body+.82*unit(growl))
    # Aperiodic cylinder noise gives detail above the main firing orders.
    ticks=(np.exp(-((k+.056)/.027)**2)+.408*np.exp(-((k-.268)/.041)**2))*power
    rattle=cyc_noise(r,s,474.,2210.,3)+.77*cyc_noise(r,s,1880.,6630.)
    rattle*=.127+ticks*1.286
    rattle=unit(rattle)
    breath=.51+.54*np.exp(-((k-.143)/.166)**2)*power
    breath*=1.+.081*np.sin(2.*crank)+.053*np.sin(5.*crank+.72)
    inlet=cyc_noise(r,s,109.,387.)+.68*cyc_noise(r,s,362.,1040.)
    inlet+=.34*cyc_noise(r,s,947.,2200.,3)
    inlet=unit(inlet*breath)
    return body,rattle,inlet,breath

def blower(r,t,speed,base=.79):
    """Gear mesh and a wide turbo whistle under load."""
    s=duration(t)
    tone=shaft(r,t,speed,[(1,-1.7),(2,-5.7),(3,-7.2),(4,-11.3),(6,-13.7)],.0097,1.37)
    airy=wind(r,s,speed*.87,speed*2.31,4.6,1.36,5)
    neutral=wind(r,s,speed*.27,speed*1.87,2.4,.65,2)
    return unit(tone*base+airy+.51*neutral)

def lancer(t,r,full,body,gear,throat,stroke):
    s=duration(t)
    x=blank(s)
    mix(x,body,2.52 if full else 2.31)
    mix(x,gear,-10.11 if full else -8.97)
    mix(x,throat,-3.93 if full else -5.27)
    # The low diesel knock and harmonic vibration are separate from the
    # radiator fan and injection buzz in the field recordings.
    if full:
        block=tiled(r,'truck',23.836,5.25,s,1.113,185.,6010.)
        turbo=tiled(r,'truck',18.142,4.386,s,1.28,321.,7110.)
        chassis=tiled(r,'road',24.377,13.815,s,1.311,57.,317.)
    else:
        block=tiled(r,'truck',.147,8.35,s,.881,126.,6550.)
        turbo=tiled(r,'truck',9.284,7.86,s,.71,327.,6490.)
        chassis=tiled(r,'idle',16.43,9.738,s,1.13,52.,216.)
    mix(x,block*(.81+.47*stroke),-2.27 if full else -.586)
    mix(x,turbo,-5.94 if full else -6.68)
    mix(x,chassis,-6.44 if full else -5.83)
    mix(x,blower(r,t,884. if full else 493.,.616),-12.47 if full else -17.9)
    mix(x,wind(r,s,47.,136.,3.8,1.71),-5.31 if full else -7.3)
    mix(x,wind(r,s,1950.,6140.,4.7,1.62),-16.85 if full else -17.73)
    if full:x=cycle_eq(x,(108.,3.8,1.76),(327.,-2.37,2.1))
    return cycle_eq(x,(71.,1.89,.9),(143.,1.31,1.),(461.,-1.04,.84),(1120.,-1.48,.61),(2470.,1.31,1.))

def jackal(t,r,full,body,gear,throat,stroke):
    s=duration(t)
    x=blank(s)
    # Cross-plane exhaust, offset second runner and a chesty airbox.
    other,rattle,throat_b,cycles=piston(r,t,3,full,IDLE[3]*(2.25 if full else 1.),.163)
    mix(x,body,3.54 if full else 2.74)
    mix(x,other,-5.04 if full else -6.84)
    mix(x,gear,-11.71 if full else -12.56)
    mix(x,throat,-3.93 if full else -5.38)
    mix(x,throat_b,-7.34)
    if full:
        muffler=tiled(r,'idle',13.223,12.41,s,2.347,67.,547.)
        grille=tiled(r,'truck',31.518,5.229,s,1.278,301.,4300.)
        chassis=tiled(r,'road',35.673,11.967,s,1.18,49.,325.)
    else:
        muffler=tiled(r,'idle',2.141,5.57,s,1.044,35.,416.)
        grille=tiled(r,'truck',.48,7.862,s,.738,247.,3220.)
        chassis=tiled(r,'road',9.611,8.732,s,.735,43.,231.)
    mix(x,muffler,-2.58 if full else -2.13)
    mix(x,grille*(.611+.83*cycles),-5.74 if full else -6.22)
    mix(x,chassis,-7.06 if full else -8.93)
    mix(x,blower(r,t,543. if full else 326.),-16.37 if full else -20.46)
    mix(x,wind(r,s,686.,3970.,4.78,1.59)*stroke,-14.21 if full else -15.89)
    mix(x,wind(r,s,1790.,8120.,4.7,1.62),-18.22 if full else -18.96)
    return cycle_eq(x,(129.,1.93,.7),(276.,1.48,1.6),(439.,-1.72,.84),(718.,-1.19,.77),(1630.,1.57,.79))

def patrol(t,r,full,body,gear,throat,stroke):
    s=duration(t)
    x=blank(s)
    # Twin outboards, one very slightly high on its governor.
    other,rattle,throat_b,cycles=piston(r,t,1,full,IDLE[1]*(2.25 if full else 1.),.34,1)
    mix(x,body,-2.68 if full else .74)
    mix(x,other,-5.03 if full else -2.96)
    mix(x,throat,-5.44 if full else -4.31)
    mix(x,gear,-14.58 if full else -15.96)
    if full:
        motor=tiled(r,'marine',56.691,11.84,s,1.,67.,3150.,.92)
        shroud=tiled(r,'marine',128.631,9.61,s,1.014,314.,9630.,.78)
    else:
        motor=tiled(r,'marine',9.248,9.82,s,.4445,41.,960.,.84)
        shroud=tiled(r,'marine',84.807,9.33,s,.783,342.,5610.,.79)
    mix(x,motor,2.69 if full else 1.03)
    mix(x,shroud,-5.81 if full else -8.83)
    mix(x,blower(r,t,683. if full else 302.,.887),-13.59 if full else -16.9)
    # Cavitation at the propeller. A quieter spray loop follows vessel motion.
    mix(x,wind(r,s,521.,1840.,3.13,1.86)*cycles,-14.31 if full else -16.01)
    mix(x,wind(r,s,76.,307.,2.83,1.37)*stroke,-8.96 if full else -6.64)
    mix(x,wind(r,s,1560.,8500.,3.22,1.74),-18.26 if full else -19.66)
    return cycle_eq(x,(146.,1.86,.89),(271.,.61,.91),(671.,-1.36,.63),(1470.,-1.87,.78))

def motor(kind,full):
    name=('VDrive' if full else 'VIdle')+str(kind)
    r=random(name)
    t=clock(PERIOD[kind])
    source=piston(r,t,kind,full,IDLE[kind]*(2.25 if full else 1.))
    x={0:lancer,1:patrol,3:jackal}[kind](t,r,full,*source)
    x=cycle_eq(x,(2730.,(-2.9 if kind==0 else -4.12),.614),(7530.,-2.95,.57))
    return loop(name,x,-16.72 if full else -17.51,-2.66,29.,11700.,.976,1.31)

def build():
    for k in IDLE:
        for i in [False,True]:motor(k,i)
        print(f'Rendered both load states of vehicle {k}',flush=True)

if __name__=='__main__':build()
