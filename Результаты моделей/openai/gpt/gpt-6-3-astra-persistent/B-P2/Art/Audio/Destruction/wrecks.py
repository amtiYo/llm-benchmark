"""Fuel and vehicle destruction, sea impacts and submerged pressure."""
from ordnance import *

def ignition(r,k,seconds):
    x=blank(seconds)
    # A rush of expanding fire, delayed puffs and diminishing loose metal.
    layer(x,.003,mist(r,seconds-.123,73.,326.,.059,.198,.526,1.21,17.),-7.4,71.)
    layer(x,.031,mist(r,seconds-.173,243.,1060.,.132,.239,.567,1.62,19.),-10.,72.)
    layer(x,.107,mist(r,seconds-.276,874.,3860.,.116,.201,.477,2.77),-16.4,53.)
    pitch=r.uniform(.773,.913)
    at=(.328,.574,.467)[k]
    z=track('fire',.0,1.247,pitch,53.,9350.,.001,.23)
    layer(x,at,z,-8.7,31.)
    layer(x,at+.013,gas(r,.518,132.,.093,-1.7,.91),-8.3,36.)
    layer(x,at+.016,mass(r,68.,.312,2.22),-10.1,29.)
    layer(x,at+.022,roll(r,.924,.13,224.),-13.2,46.)
    z=track('scrap',SCRAP[(2*k+1)%6],1.169,pitch*.829,153.,11200.,.002,.316)
    layer(x,at+.048,z,-15.7)
    for j in range(5):
        t=r.uniform(.7,1.836)+.192*j
        p=r.uniform(117.,378.)
        layer(x,t,gas(r,.169,p,.011,-1.3,.77),-14.4-2.6*j)
        layer(x,t+.007,plate(r,p*2.,.039,.213),-20.-1.61*j)
        layer(x,t+.013,track('sheet',SHEET[j%3]+.248,.323,pitch,337.,12700.,.001,.155),-17.3-1.6*j)
    return fade(x,.001,.194)

def embers(r,k,seconds):
    x=blank(seconds)
    source=track('crackle',(1.087,11.073,17.731)[k],seconds,r.uniform(.79,1.06),416.,13710.,.036,.543)
    # Short snaps can rise well above a bed of fire. Ride the rare outliers
    # before layering them so the later crackling remains audible.
    y=setlevel(source,-7.2,31.)
    y=contain(y,.784,release=.013)
    layer(x,.0,y,-12.1,44.)
    layer(x,.212,mist(r,seconds-.392,61.,217.,.149,.57,1.37,1.42,16.),-10.2,89.)
    layer(x,.154,mist(r,seconds-.224,211.,837.,.227,.453,1.23,1.74,21.),-11.7,74.)
    layer(x,.071,mist(r,seconds-.121,650.,3540.,.24,.594,1.1,2.34),-14.8,62.)
    for j in range(36):
        at=.108+seconds*.913*r.uniform(.02,.954)
        s=r.uniform(.47,1.348)
        level=r.uniform(-20.,-11.)-at*2.7
        layer(x,at,shot_tick(r,8960.*s,.0021/s),level,6.)
        if r.random()<.44:
            layer(x,at+.002,dull(r,523.*s,.0049,.68),level+1.6,6.)
    return fade(x,.094,.743)

def wreck(k):
    key='DWreck'+str(k)
    r=random(key)
    v=VOICES['Wreck']
    secs=v.lengths[k]
    x=blank(secs)
    p=pressure(r,v,k+1)
    play(x,.0,p)
    x+=reflections(r,v,secs,p)
    layer(x,.026,ignition(r,k,3.319),-12.4,57.)
    layer(x,.007,metal(r,k,1.819,.847),-13.6,24.)
    z=glass(r,k,1.331,.942)
    layer(x,r.uniform(.049,.114),z,-18.7,13.)
    layer(x,.169,rain(r,2.432,'iron',81,.804,True),-19.7,13.)
    layer(x,.103,flex(r,.559,.663),-18.1,31.)
    a=track('fall',.029,2.452,r.uniform(.774,.938),214.,9460.,.011,.699)
    layer(x,.292,envelope(a,.067,.081,.651),-17.2,53.)
    layer(x,.399,embers(r,k,secs-.417),-21.1,51.)
    layer(x,.079,roll(r,1.361,.237,89.),-15.6,56.)
    x=eq(x,(83.,1.4,.74),(278.,-.87,.91),(1770.,1.1,.68),(5140.,-.91,.71))
    return master(key,x,v.master_db,v.peak,34.,16200.,.000113,.239,.852)

def submerged(r,k,v,seconds):
    x=blank(seconds)
    s=r.uniform(.887,1.07)
    q=pressure(r,v,k)
    layer(x,.0,color(q,34.,2160.,3),-5.8,23.)
    layer(x,.001,mass(r,57.*s,.474,2.394),-6.2,31.)
    layer(x,.004,gas(r,.417,114.*s,.078,-2.7,.876),-7.6,45.)
    # Lower pressure repeats below the surface with progressively less treble.
    p=(.114,.167,.136)[k]
    for j in range(3):
        at=p*(1.+j*.861)
        cut=1180./(1.+j*.58)
        a=mass(r,(69.+9.*j)*s,.367,2.123)
        layer(x,at,color(a,31.,cut),-8.2-3.61*j,33.)
        layer(x,at+.013,roll(r,.479,.106,149.*s),-10.4-3.04*j,47.)
    y=track('bubble',(1.633,6.278,16.67)[k],1.996,r.uniform(.671,.924),97.,1660.,.06,.31)
    layer(x,.062,envelope(y,.081,.231,.448),-15.,63.)
    layer(x,.099,roll(r,seconds-.152,.394,66.*s),-13.1,83.)
    return fade(x,.00027,.237)

def column(r,k,seconds):
    x=blank(seconds)
    s=(.897,.837,.978)[k]
    # The surface opens and air follows it. The upper return comes later,
    # after spray has had time to fall on the surrounding surface.
    layer(x,.0,rinse(r,.692),-8.7,31.)
    y=track('splash',.001,2.542,.769*s,243.,15200.,.009,.423)
    y=envelope(y,.013,.092,.387,.811)
    layer(x,.027,y,-6.1,46.)
    y=take('water',.044,1.639,.693*s,121.,12700.,.049,.298)
    layer(x,.062,envelope(y,.049,.218,.526),-6.6,66.)
    layer(x,.034,mist(r,1.13,236.,1417.,.043,.081,.217,1.49),-9.7,66.)
    layer(x,.044,mist(r,1.21,1270.,5670.,.071,.153,.279,2.16),-11.2,57.)
    layer(x,.077,mist(r,1.53,5170.,13000.,.081,.19,.367,2.7),-16.5,47.)
    for j in range(5):
        at=r.uniform(.483,.712)+.229*j
        a=take('water',.136+.241*j,.897,r.uniform(.71,1.19),376.,13400.,.109,.276)
        layer(x,at,a,-12.2-j*1.52,49.)
        b=track('splash',.523+.229*j,.877,r.uniform(.719,1.34),841.,12900.,.098,.361)
        layer(x,at+.081,b,-13.1-j*1.927,49.)
    z=track('splash',1.148,1.36,1.041*s,831.,13700.,.086,.558)
    layer(x,1.243,z,-19.2,31.)
    return fade(x,.0007,.299)

def water(k):
    key='DWater'+str(k)
    r=random(key)
    v=VOICES['Water']
    secs=v.lengths[k]
    base=submerged(r,k,v,secs)
    spray=column(r,k,secs-.113)
    x=blank(secs)
    layer(x,.0,base,-8.,31.)
    layer(x,.018,spray,-13.4,41.)
    layer(x,.0,terrain(r,base,secs,1.32),-19.,46.)
    layer(x,.143,terrain(r,spray,secs,1.123),-22.1,61.)
    layer(x,.117,vista(r,secs,.93),-23.4,64.)
    x=eq(x,(69.,1.86,.79),(173.,1.7,.84),(477.,-.9,.79),(2480.,1.27,.85))
    return master(key,x,v.master_db,v.peak,33.,14900.,.000173,.273,.769)

if __name__=='__main__':
    for i in range(3):wreck(i);water(i)
