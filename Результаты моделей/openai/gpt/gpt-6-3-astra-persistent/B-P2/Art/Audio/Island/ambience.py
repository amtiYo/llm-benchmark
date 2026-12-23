"""Non-synchronous recording beds blend with physical terrain cover."""
from edit import *

def mix(x,lo,hi,width):
    x=filter(x,lo,hi)
    x=x.mean(axis=1,keepdims=True)*(1-width)+x*width
    return unit(x)
def bed(name,x,cross,level=-20):
    y=seam(filter(x,34,13230),cross)
    save(name,y,level,-4,False,32000)

# Two different shore rhythms, with asymmetric foam detail past the break.
x=mix(load('wash',3,33),71,10492,.87)
q=seam(filter(load('surf',1.2,17),51,12820),1.25)
q=np.tile(q,(3,1))[:len(x)]
q[:,1]=np.roll(q[:,1],16825)
bed('ASurf',x*.84+unit(q)*.64,4.0,-17.5)
# Separate wind above the canopy and the nearer rustle of moving leaves.
y=mix(load('oak',3.,29.),56,4700,.64)
top=y+.38*unit(filter(y,76,571))
bed('AWind',top,4.0,-18.5)
x=mix(load('oak',53.,33.),400,12340,.94)
x+=.51*mix(load('oak',102.,33.),83,3640,.81)
bed('AWoods',x,3.8,-19)
# The recording is in a wide mid-side array. Pull energy toward the centre.
x=mix(load('denia',3.,39.),461,12621,.53)
x+=.22*mix(load('denia',48.,39.),380,4370,.7)
bed('AField',x,3.0,-20.4)
# Sheltered rooms retain deep air gusts and very faint resonances.
t=seconds(19.2)
x=mix(load('oak',82.,19.2),51,571,.44)
for j,f in enumerate((59,80,126,133,259)):
    p=rng.uniform(-.51,.51)
    tone=air(t,f*.986,f*1.014)
    x+=pan(tone*(.19+.078*sine(t,.17+j*.035)),p)/(1+j*.29)
bed('ARoom',x,2.4,-20.8)
# Free-fall. Wide turbulent air, lower helmet rumble, intermittent edge flutter.
t=seconds(15)
x=mix(load('oak',18.,15),33,5480,.65)*.59
pulse=.6+ease(-.62,.87,air(t,1.1,2.9))*.33
x+=pan(air(t,38,155)*pulse,.07)
for k in [-1,1]:
    buzz=air(t,141,281)*(.88+.08*np.sin(tau*63*t)+.18*air(t,7,23))
    x+=pan(buzz*.34+air(t,243,2632)*.34+air(t,2643,6300)*.187,k*.94)
bed('AFree',x,3.0,-16.8)
# These are short, geographically placed calls. The mixer positions them
# outside buildings so they turn with the listener and are muted by walls.
for idx,(start,end) in enumerate([(0.12,3.46),(8.03,11.31),(17.83,21.93),(22.55,26.31)]):
    y=load('bird',start,end-start,False)
    save('ABird'+str(idx),filter(y,1201,9870),-20.8,-5,head=.13,tail=.27)
for idx,(start,end) in enumerate([(5.82,8.94),(12.47,15.30),(18.33,21.88),(31.48,35.88)]):
    y=load('gulls',start,end-start,False)
    save('AGull'+str(idx),filter(y,516,8788),-20.3,-4.5,head=.43,tail=.72)
