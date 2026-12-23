"""Original interface palette. Mechanical transients, brass pings and switch noise."""
from edit import *

def struck(t,f,d=.085,h=1.):
    x=np.zeros(len(t))
    for k,j in enumerate((1.,1.486,2.553,3.911,4.118,6.176,8.209)):
        x+=np.sin(t*tau*f*j+np.pi*k*.269)*np.exp(-t*(1+.31*k)/d)*h**k/(1+k*.78)
    return x*ease(0,.0013,t)
def click(t,scale=1.):
    return (air(t,620,8900)*.71+air(t,100,1210)*.97)*np.exp(-264*t*scale)+struck(t,1311*scale,.006,.81)
def thunk(t,f=131,l=.047):
    return (sine(t,f*(.91+.8*np.exp(-56*t)))+.35*air(t,71,681))*np.exp(-t/l)
def pulse(t,f,d):
    return (sine(t,f)*.91+sine(t,f*2)*.11+.019*air(t,800,4120))*ease(0,.003,t)*ease(d,d-.005,t)

t=seconds(.11)
save('UClick',click(t,.93)+.71*thunk(t,285,.01)+.38*struck(t,1536,.009),-16,-4,head=.00034,tail=.01)
for u,f,chord in [('UHit',961,571),('UArmor',1620,854),('UHead',2016,1044)]:
    t=seconds(.235)
    y=.72*thunk(t,159,.027)+.63*click(t,1.3)+.49*struck(t,chord,.026)
    add(y,.013,struck(t,f,.033,.79),.39)
    if u=='UArmor':add(y,.028,air(t,3320,9460)*np.exp(-t*48),.17)
    if u=='UHead':add(y,.016,struck(t,1304,.082,.64),.33)
    save(u,y,-16,-2.8,head=.0005)
t=seconds(.44)
y=1.2*thunk(t,89,.094)+.69*struck(t,928,.054)+.43*click(t)
add(y,.066,struck(t,1225,.069,.76),.44)
add(y,.081,thunk(t,154,.048),.58)
save('UKill',y,-16,-3.3,head=.0004)
t=seconds(.63)
y=click(t,1.33)*.41+.61*struck(t,741,.04,.5)
add(y,.064,struck(t,1108,.094,.72),.7)
save('UPickup',y,-21,-4.5,head=.0011)
t=seconds(.72)
y=thunk(t,185,.019)+.41*struck(t,1283,.12,.43)
add(y,.042,pulse(t,1555,.053),.18)
save('UPing',y,-19,-4)
for name,base,tones in [('UWarning',817,[1,1,1.334]),('UHull',478,[1,1.5,1,1.5]),('UTrack',757,[1,1.2]),('UMap',651,[1.,1.26,1.5])]:
    t=seconds(1.11)
    y=np.zeros_like(t)
    for k,j in enumerate(tones):
        at=.154*k
        add(y,at,pulse(t,base*j,.084 if k!=len(tones)-1 else .166),.63)
        add(y,at,struck(t,base*j,.26,.27),.12)
        add(y,at,air(t,2420,6410)*np.exp(-t*37),.021)
    y=filter(y,233,4190)
    save(name,y,-20,-6)
t=seconds(1.68)
y=(sine(t,2980+172*np.exp(-t*7)+4*np.cos(t*23))+.23*sine(t,4420)+.97*air(t,2815,7204))*np.exp(-t*1.95)
save('URing',y,-24,-8,head=.047,tail=.21)
t=seconds(.46)
y=thunk(t,47,.043)
add(y,.144,thunk(t,68,.055),.73)
save('UBeat',filter(y,39,242),-17,-4)
