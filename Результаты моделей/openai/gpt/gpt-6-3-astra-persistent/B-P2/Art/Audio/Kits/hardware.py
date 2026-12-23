"""Mechanisms, glove contact and complete install cues for Fittings.inl."""
from kitmix import *

MOUNTS={'Can':1.72,'MX':1.44,'Lamp':1.26}
PICKS=[6.30499,9.48773,24.01291,14.85104,18.87465,19.90449,20.80113,
        28.97053,33.42798,36.50761,40.32873,44.55122,13.07644,39.18919]

def contact(r,index,speed=.85,base=640.,weight=.47,length=.136):
    """Short lens contact heard through both its housing and the softer receiver."""
    x=blank(length)
    rate=speed*r.uniform(.953,1.079)
    direct=part('optic',PICKS[index],length*.91,rate,219.,12460.,.000113,.019)
    direct=eq(direct,(712.,2.55,.976),(3210.,-1.727,1.19),(7240.,-1.316,.77))
    play(x,.00018,setlevel(direct,-8.07,5.))
    play(x,.00127,foley.dull(r,base*.456,.00583,.176),-6.49+9.4*weight)
    play(x,.00171,foley.spring(r,base,.00876,.19),-6.63)
    return setlevel(fade(x,.00007,.019),-6.,6.)

def ratchet(r,length,speed,at=1.33486):
    """Cut several partial strokes to get a short, uneven locking sound."""
    x=blank(length)
    z=part('pawl',at,length,speed,1081.,11400.,.00017,.014)
    z=eq(z,(3700.,1.16,.89),(7600.,-3.72,.706))
    play(x,.0,setlevel(z,-8.88,5.))
    t=clock(length)
    teeth=grain(r,length,519.,2410.,2)*drift(r,length,117.,2.51)
    teeth*=ease(t,.0,.011)*ease(t,length,length*.737)
    play(x,.0,setlevel(teeth,-16.53))
    return setlevel(fade(x,.00012,.013),-6.,7.)

def cloth_move(r,length,speed=.85,rough=1.):
    """Light glove movement beneath a heavier cuff, then a short strap drag."""
    x=blank(length)
    play(x,.0,foley.sleeve(r,length,speed,.416,rough),-.9)
    play(x,length*.064,foley.sleeve(r,length*.84,speed*1.163,.667,rough),-2.1)
    swish=stipple(r,length,int(length*146.),(1830.,9920.),.0017)
    t=clock(length)
    swish*=ease(t,.0,.071)*ease(t,length,length*.814)
    play(x,.0,setlevel(swish,-23.7))
    return setlevel(fade(x,.0036,.017),-6.)

def bridge(r,on):
    """Movement of the spring, felt stop, then the separate metal catch."""
    size=1. if on else 1.071
    length=.365*size
    x=blank(length)
    play(x,.004,foley.click(r,26,1.013,9810.,.061),-7.9)
    play(x,.011,contact(r,4 if on else 5,.982,916.,.257),-2.74)
    play(x,.033,foley.spring(r,1071. if on else 873.,.00917),-12.31)
    play(x,.025,cloth_move(r,.225,.84),-7.21)
    # A short mechanical scrape in the moving yoke. The final arc in the
    # actual animation decelerates just ahead of the stop.
    t=clock(.222)
    trace=grain(r,.222,581.,3450.,2)*drift(r,.222,51.,4.471)
    trace*=ease(t,.003,.069)*ease(t,.222,.17)
    play(x,.042,setlevel(trace,-19.436))
    stop=.277 if on else .293
    play(x,stop-.039,contact(r,9 if on else 10,.893,716.,.31),-4.231)
    play(x,stop-.009,foley.dull(r,273.,.01131,.133),-3.713)
    play(x,stop,contact(r,0 if on else 1,.744 if on else .681,637.,.687,.084))
    play(x,stop+.007,foley.click(r,13 if on else 12,.943,10600.,.055),-8.37)
    play(x,stop+.017,foley.spring(r,701. if on else 542.,.00772,.124),-8.95)
    return setlevel(fade(x,.0004,.018),-6.,7.)

def flip(on):
    key='GFlip'+('Up' if on else 'Down')
    r=random(key)
    x=bridge(r,on)
    return bounce(key,microspace(x,r,-20.56),target=-6.93,rms10=-16.61,highpass=109.,drive=.66,end=.019)

def lamp(on):
    """One clean switch pulse and a quieter return inside a rubber surround."""
    key='GLamp'+('On' if on else 'Off')
    r=random(key)
    src='push' if on else 'release'
    s=.912 if on else .826
    x=blank(.204 if on else .215)
    play(x,.0,cloth_move(r,.156,.931),-8.17)
    play(x,.0047,foley.dull(r,271.,.00511,.17),-3.61)
    strike=part(src,.0,.069,s,711.,16300.,.000037,.008)
    play(x,.013,setlevel(strike,-7.12,2.4))
    play(x,.013,foley.spring(r,894. if on else 697.,.00436,.312),-6.2)
    play(x,.016,contact(r,2 if on else 7,1.27,1490.,.361,.066),-5.31)
    release=part(src,.13778 if on else .15391,.041,s*1.103,611.,14060.,.000058,.009)
    at=.109 if on else .139
    play(x,at,setlevel(release,-13.21,2.3))
    play(x,at+.00027,foley.dull(r,451.,.0049,.31),-7.62)
    play(x,at+.003,foley.spring(r,1190.,.00431,.29),-10.7)
    return bounce(key,microspace(x,r,-21.84),target=-8.66,rms10=-19.68,highpass=164.,drive=.47,end=.021)

def install(kind):
    """Frame-locked installation gesture with equipment-specific contacts."""
    key='GFit'+kind
    r=random(key)
    seconds=MOUNTS[kind]
    x=blank(seconds)
    n=list(MOUNTS).index(kind)
    w=(.814,.979,1.064)[n]
    def at(fraction,z,level=0.):play(x,fraction*seconds,z,level)
    # Release the support hand, lower it to the pouch and bring out the part.
    at(.008,cloth_move(r,seconds*.171,.91*w),-8.3)
    at(.023,foley.click(r,[24,14,15][n],.817*w,7190.,.106),-9.17)
    at(.066,foley.dull(r,194.*w,.00961,.21),-6.6)
    at(.129,cloth_move(r,.206*seconds,1.117*w),-9.17)
    at(.169,contact(r,[8,10,9][n],.913*w,431.*w,.16),-6.03)
    at(.245,foley.sleeve(r,.214*seconds,.714*w,.192),-7.81)
    at(.274,foley.click(r,35,.931*w,10100.,.071),-9.79)
    at(.317,cloth_move(r,.166*seconds,.979*w,.81),-9.83)
    if kind=='Can':
        # The hand travels along the axis, stops and turns the witness tab.
        at(.439,contact(r,11,.83,647.,.487),-2.4)
        at(.452,foley.drag(r,.157,.923,.17),-5.373)
        at(.477,ratchet(r,.077,.731,1.96319),-10.04)
        at(.511,foley.spring(r,1430.,.01264,.216),-9.13)
        at(.545,contact(r,2,.741,781.,.27),-5.37)
        at(.565,foley.dull(r,196.,.01341,.216),-1.41)
        at(.571,contact(r,0,.681,502.,.763))
        at(.579,foley.click(r,26,.684,7610.,.076),-5.61)
        at(.579,ratchet(r,.113,.586,.68642),-4.01)
        at(.592,foley.sleeve(r,.134,.691,.513),-5.21)
        at(.643,contact(r,6,.844,761.,.456),-2.83)
        at(.65,foley.spring(r,764.,.01431,.156),-6.21)
        at(.656,contact(r,4,.936,1163.,.206,.071),-3.43)
    elif kind=='MX':
        at(.498,foley.sleeve(r,.124,.98,.627),-5.28)
        at(.514,contact(r,7,1.113,814.,.196),-4.31)
        at(.527,foley.drag(r,.073,.973,.61),-6.011)
        at(.554,ratchet(r,.051,.723,.04667),-8.33)
        at(.563,foley.dull(r,244.,.00987),-2.26)
        at(.57,contact(r,3,.764,649.,.64))
        at(.578,contact(r,1,1.014,893.,.444),-3.76)
        at(.604,foley.sleeve(r,.082,.891,.52),-6.77)
        at(.635,contact(r,6,1.041,590.,.367),-4.61)
        at(.654,contact(r,12,.941,970.,.411),-1.73)
        at(.666,foley.spring(r,816.,.00934,.218),-6.72)
        # Auto-fold after seating. Match the pose header's .743 to .926 arc.
        fold=bend(bridge(r,False),.293/(.184*seconds))
        at(.742,fold,-1.23)
    else:
        at(.472,contact(r,9,.937,994.,.31),-5.73)
        at(.486,foley.drag(r,.089,1.164,.432),-5.91)
        at(.531,contact(r,7,1.031,1197.,.183),-3.62)
        at(.551,ratchet(r,.043,.82,1.97719),-8.77)
        at(.565,foley.dull(r,276.,.00763,.246),-2.16)
        at(.571,contact(r,13,.962,934.,.61))
        at(.576,foley.click(r,22,1.223,11380.,.063),-7.43)
        at(.601,foley.sleeve(r,.073,1.113,.49),-7.77)
        at(.64,contact(r,5,1.131,1263.,.174),-4.11)
        at(.659,contact(r,12,1.027,871.,.319),-1.38)
    # Glove turns free and the hands settle back into a two-hand hold.
    at(.674,cloth_move(r,.143*seconds,.928*w),-8.13)
    at(.728,foley.click(r,27,1.31*w,6810.,.086),-10.08)
    at(.8,cloth_move(r,.192*seconds,.857*w),-8.7 if n!=1 else -9.34)
    at(.924,foley.dull(r,179.*w,.0087,.257),-4.42)
    at(.947,foley.click(r,35,.941*w,8190.,.084),-6.631 if n!=1 else -9.61)
    x=eq(x,(245.,1.66,.82),(4470.,-1.41,.844),(10050.,-1.97,.91))
    return bounce(key,microspace(x,r,-21.47),target=-6.37,rms10=-16.041,highpass=92.,drive=.73,end=.034)

def shove(i):
    """The prop and coat move past the camera. Leave the hit to game logic."""
    key='GShove'+str(i)
    r=random(key)
    seconds=.568
    x=blank(seconds)
    w=(1.017,.844)[i]
    play(x,.002,cloth_move(r,.109,w,.746),-4.96)
    play(x,.024,foley.click(r,24 if i==0 else 12,.843*w,7310.,.079),-8.94)
    play(x,.043,foley.dull(r,233.*w,.00637,.187),-5.67)
    # Shoulder movement starts behind the camera. The two noisy treble
    # layers arrive separately, before the .34 phase of the action.
    play(x,.057,cloth_move(r,.151,.877*w,1.31),-1.11)
    t=clock(.214)
    wave=grain(r,.214,97.*w,436.*w,3)+.58*grain(r,.214,426.*w,1270.*w)
    edge=grain(r,.214,980.*w,5950.*w,2)
    cross=ease(t,.014,.124)
    wave*=cross*ease(t,.188,.129)
    edge*=ease(t,.036,.091)*ease(t,.164,.1)
    air=wave*drift(r,.214,62.,1.64)+.53*edge*drift(r,.214,143.,2.33)
    play(x,.049,setlevel(air,-6.47,12.))
    play(x,.112,foley.click(r,26,.992*w,10500.,.074),-7.481)
    play(x,.129,foley.spring(r,723.*w,.00641),-13.504)
    play(x,.142,foley.dull(r,216.*w,.0081,.31),-4.17)
    play(x,.217,foley.sleeve(r,.142,.87*w,.31,.771),-6.49)
    play(x,.298,cloth_move(r,.174,.973*w,.91),-4.27)
    play(x,.327,contact(r,8 if i==0 else 11,.84*w,536.*w,.26),-7.49)
    play(x,.38,foley.sleeve(r,.174,.938*w,.43,.84),-7.02)
    play(x,.417,foley.dull(r,193.*w,.00924,.177),-3.316)
    play(x,.432,foley.click(r,35,.83*w,7510.,.081),-6.62)
    play(x,.479,foley.sleeve(r,.084,1.021*w,.341),-9.17)
    phase=clock(seconds)
    clearance=ease(phase,.155,.19)*ease(phase,.256,.219)
    x*=amp(-11.7*clearance)
    x=eq(x,(211.,2.23,.846),(840.,1.36,.734),(3170.,-1.69,.738))
    return bounce(key,microspace(x,r,-20.71),target=-6.637,rms10=-16.267,highpass=83.,drive=.61,end=.032)

def night(down):
    """The Tern tilt joint. Movement timing follows BWNight::Tilt in ArmNight.inl."""
    key='GNV'+('Down' if down else 'Up')
    r=random(key)
    seconds=.76
    x=blank(seconds)
    t0=seconds*(.227 if down else .296)
    stop=seconds*(.704 if down else .773)
    # Raising the forearm, then glove contact with the ribbed slide control.
    play(x,.0021,cloth_move(r,t0+.069,.934 if down else 1.078,1.173),-6.64)
    play(x,.034,foley.dull(r,172. if down else 192.,.00917,.177),-7.64)
    play(x,t0-.070,foley.sleeve(r,.107,.78,.62,.847),-5.22)
    play(x,t0-.032,contact(r,13 if down else 11,.911,751.,.23,.081),-5.31)
    play(x,t0-.014,foley.dull(r,217.,.0101,.184),-4.11)
    play(x,t0-.002,contact(r,1 if down else 0,.873 if down else .812,848.,.631,.107),-1.11)
    play(x,t0+.005,foley.click(r,26 if down else 27,.846,8890.,.062),-5.18)
    play(x,t0+.019,foley.spring(r,739.,.01003,.217),-10.01)
    # Drag is irregular because two loaded surfaces share the same hinge.
    # A quiet, helmet-coupled resonance and a higher fiber chatter follow.
    move=stop-t0
    z=clock(move)
    win=ease(z,.002,move*.307)*ease(z,move,move*.736)
    p=grain(r,move,286.,1091.,3)*drift(r,move,31.,3.771)
    p+=.54*grain(r,move,1550.,5640.,2)*drift(r,move,144.,3.36)
    p*=win*drift(r,move,17.,2.017)
    play(x,t0,setlevel(p,-19.301))
    play(x,t0+.029,ratchet(r,.091,.617 if down else .734,1.98751),-14.14)
    play(x,t0+.078,cloth_move(r,move*.879,.731,.897),-7.817)
    play(x,t0+.156,foley.click(r,24,.741 if down else .819,5590.,.057),-13.386)
    play(x,t0+.178,foley.dull(r,193.,.01469,.123),-8.92)
    # Short rubber bumper contact, stop and separate metal catch.
    play(x,stop-.039,contact(r,9 if down else 12,.863,534.,.183,.108),-4.313)
    play(x,stop-.008,foley.dull(r,244. if down else 262.,.01287,.128),-1.31)
    play(x,stop,contact(r,2 if down else 6,.659 if down else .737,621.,.684,.113))
    play(x,stop+.007,foley.click(r,13 if down else 12,.884,11890.,.072),-5.48)
    play(x,stop+.014,foley.spring(r,719. if down else 636.,.00976),-9.31)
    play(x,stop+.037,contact(r,4 if down else 7,1.238,1396.,.146,.074),-7.71)
    play(x,stop+.028,cloth_move(r,seconds-stop-.033,.899,.617),-6.713)
    # Brief switch contact, amplifier hiss and a low converter overtone.
    # No musical cue or sustained idle layer.
    relay=stop+.043 if down else t0-.011
    click=part('push' if down else 'release',0.,.044,.719 if down else .837,731.,12760.,.00005,.009)
    play(x,relay,setlevel(click,-17.311,4.))
    length=.163 if down else .127
    t=clock(length)
    power=ease(t,.002,.078) if down else 1.-ease(t,.011,.107)
    hiss=grain(r,length,1540.,10220.,2)*drift(r,length,179.,.54)
    freq=4134.+279.*power+11.*np.sin(t*37.)
    coil=np.sin(np.cumsum(freq)*(2.*np.pi/RATE))
    wash=(.47*coil+hiss)*ease(t,.0,.014)*ease(t,length,length*.693)*(.32+.68*power)
    play(x,relay+.003,setlevel(wash,-31.63))
    x=eq(x,(227.,1.761,.817),(763.,1.674,1.317),(4080.,-2.67,.683),(9360.,-1.663,.71))
    return bounce(key,microspace(x,r,-20.71,.89),target=-6.698,rms10=-16.13,highpass=91.,drive=.67,end=.024)
