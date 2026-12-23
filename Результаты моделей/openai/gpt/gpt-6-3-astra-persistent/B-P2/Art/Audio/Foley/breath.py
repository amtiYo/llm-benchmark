"""One respiratory cycle per cue. All vocal events are nonverbal recordings."""
from stage import *

# Relative timing of the calmer phases, separated from the faster breaths at
# the tail of the recording. Keep the two halves independently mixable here.
SLOW=((.215,1.203),(2.559,3.588),(4.902,5.966),(7.191,8.35))
FAST=((12.131,12.363),(13.186,13.438),(14.243,14.518),(15.296,15.587))
PULSE=(1.174,1.083,1.013,.938)

def airy(r,secs,tone=1.,rise=.146):
    t=clock(secs)
    z=t/secs
    x=grain(r,secs,443.*tone,934.*tone,2)+.55*grain(r,secs,1430.*tone,3560.*tone,2)
    x+=.24*grain(r,secs,3460.,7290.,2)
    x*=ease(z,0.,rise)*ease(z,1.,rise+.129)*drift(r,secs,39.,1.16)
    return fade(x,.011,.036)

def breath(k):
    key='FBreath'+str(k)
    r=random(key)
    seconds=PULSE[k]
    x=blank(seconds)
    # Lower pressure draw, a brief catch and a more forceful breath out.
    for j in range(2):
        speed=(.968,.934,.959,.912)[k]
        at=(.001,.475*seconds)[j]
        length=seconds*(.452,.49)[j]
        left=SLOW[k][j]
        y=track('breath',left,length,speed,112.,11200.,.027,.158)
        q=track('breath',FAST[k][j],.242,.856*speed,138.,12700.,.016,.083)
        u=clock(length)/length
        y*=1.-.41*ease(u,.47,.899)
        layer(x,at,y,(-9.4,-6.8)[j],35.)
        layer(x,at+(.046,.032)[j],q,(-18.2,-17.4)[j]+k*1.66,35.)
        layer(x,at+.011,airy(r,length-.028,(.888,1.098)[j]),(-19.1,-15.9)[j])
    x=eq(x,(567.,-1.6,.89),(1480.,-1.3,1.1),(4300.,2.2,.73))
    return master(key,microspace(x,r,-27.),-18.7+k*.43,-4.,103.,12500.,.0047,.054,.24)

def pain(k):
    key='FPain'+str(k)
    r=random(key)
    sec=(.464,.508,.453,.522)[k]
    x=blank(sec)
    # Four separate, short, closed-mouth reactions. The layer of air at
    # the end carries over the same breath tone as the movement cues.
    index=(1,12,13,18)[k]
    s=(.857,.901,.869,.912)[k]
    y=track('strain'+str(index),.002,.498,s,101.,12300.,.004,.056)
    y=eq(y,(525.,-1.77,.91),(1250.,1.1,.84),(1990.,-1.6,.79))
    layer(x,.0,y,-6.2,21.)
    layer(x,.004,airy(r,.344,.899,.089),-16.)
    layer(x,.01,track('breath',FAST[k][1],.253,.883,169.,9800.,.004,.088),-13.6)
    layer(x,.124,airy(r,sec-.146,1.09,.173),-16.5)
    layer(x,.013,dull(r,138.*s,.019,.27),-18.)
    return master(key,microspace(x,r,-25.),-16.4,-3.3,89.,13400.,.0016,.061,.33)

if __name__=='__main__':
    for action in (breath,pain):
        for i in range(4):action(i)
