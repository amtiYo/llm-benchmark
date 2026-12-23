"""Large volumes of seawater returning after the initial DWater column."""
from exterior import *

SECONDS=(3.741,4.114)

def rainback(r,seconds,start,crest,fall):
    # Return times spread as the curtain fans outward. Larger drops land
    # together, followed by smaller beads swept back across the surface.
    x=blank(seconds)
    n=56
    for j in range(n):
        pos=r.uniform(.0,1.)
        at=start+(seconds-start-.27)*pos
        life=r.uniform(.043,.109)*(1.26-.66*pos)
        f=r.uniform(650.,2170.)*(.74+1.174*pos)
        y=grain(r,.269,f,min(f*4.,14500.),2)
        y*=drift(r,.269,84.,2.8)
        y=envelope(y,.008,.014,life,1.31)
        window=amp(-13.*abs(crest-at)/fall)
        play(x,at,fade(y,.004,.087)*window,r.uniform(-11.,.0))
    return fade(x,.01,.231)

def wash(k):
    key='DWash'+str(k)
    r=random(key)
    seconds=SECONDS[k]
    crest=(.751,1.031)[k]
    turn=(1.174,1.507)[k]
    s=(.857,.772)[k]
    x=blank(seconds)
    # First a hollow pressure rise under a falling column. Confine the
    # returning low wave to the middle of the cue, well after the direct blast.
    base=track('wall',(14.611,55.437)[k]-crest*s,seconds,s,43.,10800.,.213,.726)
    base=envelope(base,.358,crest+.198,1.242,1.38)
    layer(x,.0,base,-5.7,91.)
    deep=track('wall',(28.546,62.486)[k]-crest*.647,seconds,.647,32.,191.,.32,1.037)
    layer(x,.0,envelope(deep,.491,crest+.164,.809,1.57),-11.2,113.)
    layer(x,.0,mist(r,seconds,58.,258.,crest*.77,crest+.137,.774,2.1,14.),-13.6,94.)
    layer(x,.0,mist(r,seconds,635.,2790.,.409,crest+.176,.897,1.67,28.),-16.3,103.)
    # The upper sheet is bright at first and darkens in the churning foam.
    surf=track('wall',(41.071,34.146)[k],seconds-.19,1.18*s,489.,15100.,.147,.677)
    layer(x,.123,envelope(surf,crest-.127,turn-.116,.924),-9.4,87.)
    layer(x,.157,track('splash',.074,2.014,.811*s,353.,11900.,crest*.641,.964),-13.3,74.)
    layer(x,.241,track('bubble',(2.374,9.382)[k],2.026,.91*s,85.,1030.,.41,.626),-16.8,53.)
    layer(x,.0,rainback(r,seconds,.188,turn,1.782),-15.1,51.)
    # Diverging impacts across the center and outer rim of the sheet.
    for j,(offset,dbv) in enumerate(((-.217,-13.1),(-.029,-8.),(.122,-10.9),(.393,-12.1),(.603,-14.5),(.811,-16.3))):
        at=crest+offset+r.uniform(-.041,.033)
        w=r.uniform(.793,1.296)
        v=track('splash',.172+.21*j+.113*k,1.055,s*w,258.+89.*j,14300.,.037+.014*j,.516)
        layer(x,at,v,dbv,61.)
        layer(x,at+.013,mist(r,.768,122.+63.*j,769.+231.*j,.043,.091,.198,2.3),dbv-3.1,57.)
        layer(x,at+.097,take('water',2.473+.294*j+.28*k,1.21,.933*w,669.,13800.,.093,.501),dbv-3.6,42.)
    # Late broad foam, then the reflected slap returning from land.
    foam=track('wall',(6.791,47.817)[k],seconds-turn,1.031*s,199.,9720.,.161,.787)
    layer(x,turn,envelope(foam,.206,.411,.861),-13.3,88.)
    layer(x,turn+.244,mist(r,seconds-turn-.273,1490.,8910.,.162,.289,.83,2.4),-16.4,81.)
    layer(x,.036,terrain(r,x,seconds,1.124),-22.8,113.)
    x=eq(x,(68.,1.16,.71),(265.,-1.42,.78),(1324.,.87,1.2),(3314.,1.14,.91))
    return master(key,x,-14.1,-2.61,35.,14500.,.038,.251,.381)

def build():
    for k in range(2):wash(k)

if __name__=='__main__':build()
