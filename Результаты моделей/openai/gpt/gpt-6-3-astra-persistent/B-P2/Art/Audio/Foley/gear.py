"""Canopy, webbing, field treatment, radio and the pair of crate latches."""
from cargo import *

def billow(r,secs,tone=1.):
    # Air against a sheet, backed by the pressure change across it.
    t=clock(secs)
    p=grain(r,secs,66.*tone,231.*tone,2)+.74*grain(r,secs,256.*tone,846.*tone)
    q=grain(r,secs,572.*tone,1920.*tone)+.58*grain(r,secs,1380.*tone,7580.*tone)
    y=p*drift(r,secs,14.,2.1)+q*drift(r,secs,46.,2.3)*.52
    y*=ease(t,.0,secs*.21)*ease(t,secs,secs*.32)
    return y

def fabric_snap(r,weight=.91):
    x=blank(.331)
    s=weight*r.uniform(.94,1.052)
    pos=r.choice((1.493,4.063,5.646,7.823,8.369,9.961,11.132,12.407))
    layer(x,.0,track('flap',pos,.296,s,89.,13410.,.002,.139),-6.)
    layer(x,.005,mass(r,139.*s,.203,1.24/s),-7.)
    layer(x,.001,gas(r,.182,361.*s,.021,1.6,.862),-9.)
    layer(x,.007,gas(r,.142,1370.*s,.011,-2.1,.779),-13.)
    layer(x,.016,stipple(r,.121,35,(883.,13913.),.0017),-17.)
    return fade(x,.001,.067)

def opening():
    key='FChute'
    r=random(key)
    x=blank(1.461)
    layer(x,.001,links(r,.817,.86),-7.)
    layer(x,.014,track('rip',.667,.213,1.32,480.,11700.,.002,.042),-12.1)
    layer(x,.017,strap(r,.242,1.24,.367,4),-10.1)
    layer(x,.084,track('flap',6.014,.394,1.342,113.,13600.,.055,.061),-10.5)
    layer(x,.085,billow(r,.492,1.18),-8.6)
    layer(x,.168,fabric_snap(r,1.153),-9.2)
    layer(x,.219,fabric_snap(r,.877),-6.7)
    # Unfurl in Drop.cpp reaches full span at 490 ms. Stretch the canopy,
    # transfer that impulse to the shoulder straps, then sound smaller waves.
    layer(x,.275,billow(r,.742,.715),-7.5)
    layer(x,.298,fabric_snap(r,.619),-2.8)
    layer(x,.303,mass(r,82.,.343,1.96),-3.1)
    layer(x,.314,gas(r,.531,141.,.078,-.2,.826),-5.8)
    layer(x,.348,dull(r,197.,.021,.39),-8.)
    layer(x,.372,links(r,.719,.865),-7.8)
    layer(x,.395,strap(r,.219,.883,.23,7),-8.6)
    layer(x,.421,fabric_snap(r,.778),-9.7)
    layer(x,.474,track('flap',8.944,.943,.618,106.,12700.,.029,.541),-12.2)
    layer(x,.568,links(r,.973,.61),-15.)
    layer(x,.608,billow(r,.793,.879),-14.2)
    layer(x,.717,fabric_snap(r,1.173),-21.)
    layer(x,1.017,fabric_snap(r,.877),-24.)
    return master(key,microspace(x,r,-19.,1.4),-13.6,-2.6,42.,16400.,.00061,.143,.74)

def gliding():
    key='FFlutter'
    r=random(key)
    seconds=6.928
    x=blank(seconds)
    # Flapping cloth and the close rush over the straps. The much broader
    # freefall and sea wind belong to the separate environment mix.
    mix(x,tiled(r,'flap',.233,5.982,seconds,.737,121.,12000.,.526),0.)
    mix(x,tiled(r,'flap',6.183,6.968,seconds,.84,339.,13400.,.437),-7.3)
    mix(x,wind(r,seconds,87.,267.,2.6,.97),-6.8)
    mix(x,wind(r,seconds,248.,724.,4.7,1.39),-8.1)
    mix(x,wind(r,seconds,1580.,7120.,7.1,1.71),-15.3)
    for t in (.31,1.123,2.528,2.848,3.669,4.825,5.654,6.918):
        periodic_play(x,t,setlevel(fabric_snap(r,r.uniform(.81,1.216)),r.uniform(-7.,-4.),19.))
        if r.random()<.67:periodic_play(x,t+.036,setlevel(links(r,.851,.39),-13.1,9.))
    x=cycle_eq(x,(223.,-1.37,.89),(939.,1.1,.63),(4510.,-1.51,.7))
    return ambience(key,x,-18.6,-3.3,67.,14500.)

def peel(r,which,until,speed=1.,low=283.):
    begins=(.664,3.046,12.496,15.284,18.109,23.721,26.171,29.153)
    x=track('rip',begins[which],until,speed,low,14700.,.006,.052)
    y=eq(x,(4700.,-2.5,.84),(7660.,-3.8,.74),(1540.,3.2,.79))
    z=blank(until)
    layer(z,.0,y,-6.9)
    layer(z,.0,strap(r,until,.859*speed,.42,which),-9.3)
    layer(z,.026,stipple(r,until*.76,47,(960.,7700.),.0022),-15.)
    return fade(z,.001,.031)

def dressing():
    key='FHeal'
    r=random(key)
    x=blank(2.38)
    layer(x,.004,strap(r,.389,.842,.527,3),-10.4)
    layer(x,.112,links(r,1.09,.51),-15.)
    layer(x,.208,strap(r,.265,.972,.341,7),-11.6)
    layer(x,.393,peel(r,0,.289,1.091),-6.1)
    layer(x,.509,take('paper',.573,.248,1.39,752.,12300.,.016,.057),-10.5)
    layer(x,.596,strap(r,.268,1.164,.242,10),-9.7)
    layer(x,.703,dull(r,263.,.0086,.54),-15.)
    layer(x,.786,strap(r,.42,.854,.537,2),-9.6)
    layer(x,1.046,links(r,1.036,.37),-16.)
    # Two pulls at .59 and .746, synchronous with the bandage on the left forearm.
    for i,peak in enumerate((1.405,1.775)):
        layer(x,peak-.215,strap(r,.301,1.138,.482,4+i),-7.8-i)
        layer(x,peak-.183,peel(r,(2,4)[i],.198,1.56-i*.37),-9.3-i)
        layer(x,peak-.034,strap(r,.181,.827,.232,10+i),-9.-i)
        layer(x,peak-.013,dull(r,223.,.014,.38),-11.1)
        layer(x,peak+.033,track('fabric',4.324+i*.53,.123,.952,432.,12300.,.012,.051),-13.)
    layer(x,1.931,strap(r,.367,.877,.376,13),-11.)
    layer(x,2.084,links(r,.898,.48),-17.)
    layer(x,2.102,strap(r,.236,.768,.281,3),-15.)
    return master(key,microspace(x,r,-24.),-17.8,-3.8,94.,14300.,.001,.059)

def armor():
    key='FPlate'
    r=random(key)
    x=blank(1.58)
    layer(x,.001,peel(r,5,.296,1.187),-6.1)
    layer(x,.048,links(r,.873,.68),-12.)
    layer(x,.124,strap(r,.388,.79,.511,8),-9.)
    layer(x,.233,dull(r,148.,.015,.38),-12.1)
    layer(x,.254,click(r,6,.778,6520.,.122),-13.)
    layer(x,.348,strap(r,.413,.964,.533,1),-10.2)
    layer(x,.447,links(r,.776,.53),-13.3)
    layer(x,.626,strap(r,.358,1.03,.347,6),-10.5)
    layer(x,.789,plate(r,371.,.015,.103),-12.6)
    layer(x,.795,dull(r,249.,.013,.42),-10.1)
    layer(x,.856,strap(r,.473,.826,.537,5),-9.3)
    layer(x,.949,track('coat',6.117,.394,1.314,112.,10100.,.039,.109),-10.7)
    layer(x,1.096,strap(r,.286,1.153,.344,10),-8.9)
    # Below the screen edge at .87 of the action. Seat the ceramic without
    # the long metallic resonance of a steel plate or open magazine well.
    layer(x,1.332,dull(r,153.,.017,.47),-3.1)
    layer(x,1.341,plate(r,315.,.013,.117),-8.3)
    layer(x,1.353,links(r,.689,.84),-5.8)
    layer(x,1.378,strap(r,.18,.924,.401,12),-10.1)
    return master(key,microspace(x,r,-23.),-16.5,-3.5,73.,14700.,.0009,.057)

def set_fastener(heavy):
    key='FPlateSet' if heavy else 'FHealSet'
    r=random(key)
    x=blank(.349 if heavy else .314)
    layer(x,.001,strap(r,.184,.937,.265,2 if heavy else 4),-8.)
    layer(x,.018,track('rip',10.18,.123,.801 if heavy else 1.126,416.,10900.,.001,.032),-11.,8.)
    if heavy:
        layer(x,.011,click(r,24,.761,7010.,.133),-7.6)
        layer(x,.015,dull(r,204.,.011,.36),-7.5)
        layer(x,.047,links(r,.911,.71),-10.2)
        layer(x,.092,strap(r,.223,.812,.358,6),-13.)
    else:
        layer(x,.023,dull(r,304.,.009,.35),-9.)
        layer(x,.085,strap(r,.191,1.128,.391,8),-13.)
    return master(key,microspace(x,r,-23.),-17.1 if heavy else -18.1,-3.8,94.)

def radio(start):
    key='FRadioIn' if start else 'FRadioOut'
    r=random(key)
    secs=.164 if start else .231
    x=blank(secs)
    t=clock(secs)
    # A muted tactile switch and short squelch, recorded through the response
    # of a narrow-band speaker. The end burst has a two-part gate.
    motion=click(r,0 if start else 3,1.091 if start else 1.227,6370.,.081)
    layer(x,.0,motion,-7.2)
    layer(x,.003,dull(r,391.,.0063,.37),-11.)
    y=grain(r,secs,436.,3400.,4)*drift(r,secs,116.,1.4)
    y=eq(y,(1347.,3.4,1.91),(2810.,2.7,.83))
    y=np.tanh(y*.889)
    y*=ease(t,.008,.013)*ease(t,.126 if start else .19,.068 if start else .131)
    y*=.81+.19*np.sin(t*tau*101.3)
    if not start:y*=1.-.75*(ease(t,.052,.054)-ease(t,.065,.072))
    layer(x,.0,color(y,352.,3890.,3),-11.)
    note=.037 if start else .028
    tc=clock(note)
    p=tau*(1158. if start else 916.)*tc
    c=np.sin(p)+.203*np.sin(2.*p)+.12*np.sin(3.*p)
    c=fade(c,.002,.006)
    layer(x,.025 if start else .084,c,-13.7)
    if not start:
        layer(x,.126,bend(c,.788),-14.3)
        layer(x,.159,click(r,26,1.136,4700.,.071),-14.)
    return master(key,microspace(x,r,-25.,.67),-18.2,-4.,171.,7600.,.00037,.029)

def chest():
    key='FChest'
    r=random(key)
    x=blank(.683)
    # Two polymer-covered toggles against the front edge.
    for j in range(2):
        at=.005+.044*j
        layer(x,at,click(r,(5,25)[j],.782+j*.122,11700.,.137),-8.9)
        layer(x,at+.005,spring(r,565.-48.*j,.0158),-13.)
        layer(x,at+.003,dull(r,226.,.011,.63),-9.)
        layer(x,at+.028,click(r,(4,26)[j],.938,7850.,.099),-11.1)
    layer(x,.028,strap(r,.231,.736,.47,8),-10.)
    layer(x,.026,take('slide',.441,.216,.797,154.,7811.,.026,.018),-13.)
    layer(x,.074,plate(r,153.,.036,.194),-14.)
    # EaseOut((Time-OpenedAt)*3.9) reaches the hinge stop at 256 ms.
    layer(x,.247,mass(r,105.,.192,1.31),-7.6)
    layer(x,.253,dull(r,212.,.014,.69),-6.4)
    layer(x,.257,plate(r,236.,.032,.22),-10.8)
    layer(x,.265,click(r,10,.663,9900.,.242),-9.5)
    layer(x,.296,dull(r,299.,.009,.52),-11.)
    layer(x,.314,links(r,.758,1.),-10.7)
    layer(x,.352,strap(r,.274,1.128,.39,11),-14.7)
    layer(x,.441,click(r,31,.823,6190.,.1),-19.)
    return master(key,microspace(x,r,-17.8,1.09),-15.6,-3.1,57.,15400.,.00037,.073)

def all_gear():
    opening()
    gliding()
    dressing()
    armor()
    for flag in (False,True):set_fastener(flag);radio(flag)
    chest()

if __name__=='__main__':all_gear()
