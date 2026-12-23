"""Hardware, fabric and small props. Timings follow ArmPose and EBeat cues."""
from acoustics import *
from dataclasses import dataclass

@dataclass(frozen=True)
class Action:
    seconds:float
    cycle:float
    pitch:float
    frame:float
    ring:float
    coat:float
    rack:int
    stop:int
    settle:int

ACTIONS={
    # seconds, closure, speed, frame mode, decay, fabric pitch, latch / seat / release
    'Carbine':Action(2.15,.080,1.005,634.,.0123,.91,4,10,5),
    'DMR':    Action(2.90,.142,.847,501.,.0141,.84,3,7,9),
    'SMG':    Action(1.98,.064,1.146,798.,.0101,1.02,6,6,4),
    'Pistol': Action(1.65,.088,1.031,939.,.0097,1.12,12,17,14),
    'Tube':   Action(3.40,.185,.695,331.,.0198,.79,11,8,7),
    'LMG':    Action(3.55,.091,.912,474.,.0158,.85,1,6,8),
    'MG':     Action(0.,.093,.762,396.,.014,.71,5,8,3),
    'Cannon': Action(0.,.236,.528,246.,.027,.69,3,7,10),
    'Pod':    Action(0.,.113,.622,304.,.021,.76,9,10,6),
    'Coax':   Action(0.,.085,.846,543.,.015,.81,4,6,5),
    'Shotgun':Action(2.64,.126,.816,431.,.0139,.837,5,7,9),
    'Bolt':   Action(3.14,.786,.864,504.,.0147,.932,3,10,26),
}
PORTABLE=[k for k,a in ACTIONS.items() if a.seconds>0]
RELOAD=(.222,.329,.592,.728,.841,1.)

# Edges selected from three separate source sessions. Times include a short lead
# so each excision retains the recorded attack.
CUTS=(
    ('gear',1.0376,.046),  # 0 spring catch
    ('gear',1.0978,.106),
    ('gear',1.3833,.157),
    ('gear',3.0672,.076),
    ('gear',4.6303,.070),
    ('gear',4.9930,.106),
    ('gear',6.9322,.136),
    ('gear',13.9871,.174),
    ('gear',15.0817,.164),
    ('gear',16.1615,.148),
    ('gear',18.0969,.133), # 10 lower receiver
    ('slide',.3226,.117),
    ('bolt',2.2527,.091),
    ('bolt',9.0673,.081),
    ('bolt',10.9232,.112),
    ('bolt',13.0807,.097),
    ('bolt',18.7823,.120),
    ('bolt',20.9071,.157),
    ('bolt',21.1251,.124),
    ('bolt',24.8507,.124),
    ('bolt',28.4484,.105), # 20 hard return
    ('slide',.6907,.174),
    ('slide',.7964,.118),
    ('gear',12.5547,.154),
    ('gear',13.4247,.139),
    ('gear',11.0818,.132),
    ('gear',10.7754,.066),
    ('bolt',26.9464,.067),
    ('bolt',27.3200,.150),
    ('bolt',.3072,.132),
    ('gear',16.6384,.102),
    ('gear',5.5340,.093),
    ('bolt',9.1367,.135),
    ('slide',.4325,.199),
    ('slide',.1167,.201),
    ('gear',8.2357,.151),
)

def click(r,index,speed=1.,filter_hz=14600.,length=0.):
    key,at,secs=CUTS[index]
    pitch=speed*r.uniform(.986,1.019)
    x=take(key,at,secs/pitch,pitch,169.,filter_hz,.00019,.016)
    if length:x=fade(x[:count(length)],end=min(.009,length*.3))
    # Preserve the snap on bright hardware while moving fine energy out of the harshest octave.
    x=eq(x,(1030.,2.8,.74),(4700.,-.9,.95),(11500.,-3.8,.61))
    return setlevel(x,-6.,5.)

def sleeve(r,seconds,weight=.93,full=.43,roughness=1.):
    """Irregular fibers, brushed cloth and soft knuckle friction."""
    t=clock(seconds)
    z=t/seconds
    window=ease(z,.0,max(.08,full))*ease(z,1.,min(.91,full+.013))
    sweep=grain(r,seconds,82.*weight,386.*weight,2)*drift(r,seconds,23.,2.4)
    fabric=grain(r,seconds,346.*weight,1230.*weight,2)*drift(r,seconds,60.,3.7)
    fiber=grain(r,seconds,1610.*weight,6130.*weight,2)*drift(r,seconds,155.,3.3)
    x=.79*sweep+.54*fabric+.248*fiber
    x+=.061*grain(r,seconds,5370.,10600.,1)*drift(r,seconds,343.,4.)
    x+=.3*roughness*stipple(r,seconds,int(90.*seconds),(1080.,6150.),.00135)
    x*=window*drift(r,seconds,14.7*weight,2.7*roughness)
    return setlevel(x,-6.)

def dull(r,hz=220.,life=.009,grit=.36):
    x=gas(r,.107,hz,life,-3.2,.89)
    x+=grit*gas(r,.107,hz*2.7,life*.67,-1.7,.86)
    return setlevel(x,-6.)

def spring(r,frame,ring,rough=.14):
    freqs=[(frame,0.,1.0),(frame*1.41,-5.7,.62),(frame*1.83,-5.2,.97),
           (frame*2.63,-5.8,1.07),(frame*3.94,-4.9,.81),
           (frame*5.31,-8.,.75),(frame*6.28,-7.3,.51),(frame*8.15,-7.8,.48)]
    x=modes(r,ring*7.5,freqs,ring,.037)
    t=np.arange(len(x))/RATE
    x+=rough*grain(r,len(x)/RATE,frame,10440.)*np.exp(-t/ring)
    return setlevel(x,-6.,5.)

def detent(r,a,index,sharp=1.,mass_db=-4.,length=.118):
    """Convey weight through the frame, glove and the actual hardware contact."""
    x=blank(length)
    primary=click(r,index,a.pitch*sharp,14800.,min(length,.158))
    play(x,0.,primary)
    i=np.argmax(np.abs(primary[:count(.046)]))/RATE
    delay=max(0.,i-.002)
    play(x,delay,dull(r,230.*a.pitch,.0069,-.15),mass_db)
    play(x,delay,spring(r,a.frame,a.ring),-9.)
    return setlevel(fade(x,.0001,.017),-6.,6.)

def drag(r,seconds,speed,bright=.36):
    """Resistance, intermittent contact and the edge of a sliding part."""
    x=blank(seconds)
    play(x,.0,sleeve(r,seconds,.92*speed,.46),-4.1)
    src=33 if r.uniform()<.61 else 34
    speed2=np.clip(CUTS[src][2]/seconds,.52,1.94)
    play(x,.005,click(r,src,speed2),-1.)
    t=clock(seconds)
    marks=stipple(r,seconds,int(291.*seconds),(645.*speed,8150.),.0009)
    marks*=ease(t,.0,.27*seconds)*ease(t,seconds,.59*seconds)
    x+=setlevel(marks,-16.+bright*4.)
    return setlevel(fade(x,.0004,.022),-6.)

def lever_stop(r,at,base=431.,rate=.89,weight=.41,duration=.11):
    """Short high-impact metal contact and a heavier resonance through the stock."""
    x=blank(duration)
    dry=take('lift',at,duration*.92,rate*r.uniform(.953,1.065),183.,14800.,.000183,.025)
    dry=eq(dry,(1090.,3.17,.791),(3380.,-1.719,.92),(7810.,-1.367,.74))
    play(x,.0001,setlevel(dry,-7.,5.))
    play(x,.00131,dull(r,base*.579,.0091),-10.+15.*weight)
    play(x,.0023,spring(r,base,.0122,.09),-8.49)
    return setlevel(fade(x,end=.019),-6.,6.)

def rifle_work(r,a,empty):
    # ArmSpecial.inl uses elapsed seconds. The hand contacts the knob at .269,
    # extraction peaks at .505 and final lock occurs at .786.
    x=blank(1.09)
    play(x,.124,sleeve(r,.139,.87,.377),-8.4)
    play(x,.247,dull(r,197.,.0123,.29),-4.2)
    play(x,.261,click(r,26,.76,9800.,.061),-7.)
    play(x,.277,lever_stop(r,1.34526,491.,.872,.52),-1.61)
    play(x,.3,drag(r,.074,.887),-9.)
    play(x,.369,lever_stop(r,2.17371,584.,.947,.31),-5.7)
    play(x,.376,drag(r,.118,.938),-5.87)
    slide=take('lift',3.42346,.148,.985,229.,13320.,.0024,.019)
    play(x,.382,setlevel(slide,-14.53,7.))
    play(x,.465,lever_stop(r,8.28756,844.,1.092,.27),-5.39)
    play(x,.502,lever_stop(r,3.09098,451.,.884,.68))
    play(x,.518,click(r,11,.846,8340.,.055),-8.8)
    if empty:
        play(x,.561,sleeve(r,.231,.947,.509),-6.3)
        play(x,.726,click(r,35,.814,6910.,.087),-8.7)
        play(x,.815,dull(r,226.,.013),-5.2)
        return setlevel(microspace(fade(x,end=.059),r,-21.2),-6.,7.)
    play(x,.554,drag(r,.132,1.012),-5.83)
    play(x,.566,lever_stop(r,12.82593,738.,.954,.28),-6.14)
    play(x,.608,sleeve(r,.177,.979,.41),-7.91)
    play(x,.632,lever_stop(r,20.13615,516.,.847,.33,.06),-3.8)
    play(x,.682,lever_stop(r,20.19556,435.,.858,.531,.114),-.73)
    play(x,.713,click(r,13,.973,10310.,.072),-7.2)
    play(x,.776,lever_stop(r,20.51591,497.,.843,.614),1.27)
    play(x,.79,detent(r,a,4,1.149,-4.),-7.38)
    play(x,.795,sleeve(r,.178,.917,.47),-7.4)
    play(x,.927,dull(r,192.,.0114),-5.29)
    play(x,.936,click(r,27,.811,7110.,.073),-9.)
    return setlevel(microspace(fade(x,end=.043),r,-20.3),-6.,7.)

def hull_touch(r,note=1.,hardness=1.):
    # A thin cup rings over the more hollow polymer body. Its broader note
    # damps far sooner than the all-brass casing.
    x=blank(.105)
    pitch=r.uniform(.924,1.072)*note
    cup=modes(r,.096,[(2177.*pitch,-4.,.427),(3173.*pitch,-5.,.53),(4916.*pitch,-3.,.814),
                   (5367.*pitch,-3.,.73),(8010.*pitch,-7.,.37)],.0097,.024)
    tube=modes(r,.089,[(722.*pitch,0.,.71),(1189.*pitch,-4.,1.),(1880.*pitch,-7.,.64),
                   (3270.*pitch,-9.,.39)],.0072,.051)
    play(x,.00023,setlevel(cup,-9.,3.))
    play(x,.00212,setlevel(tube,-6.,5.))
    play(x,.00053,dull(r,917.*pitch,.0041,.519),-5.4)
    pop=take('lift',r.choice([5.36211,8.28684,15.19339,15.36647]),.052,pitch*.773,513.,13540.,.00021,.017)
    play(x,.00022,setlevel(pop,-11.23+hardness,5.))
    return setlevel(fade(x,.000078,.012),-6.,4.)

def hull_bounce(i):
    key='GHull'+str(i)
    r=random(key)
    x=blank(.423+r.uniform(-.041,.039))
    at=0.;gap=r.uniform(.111,.145)
    for k in range(5):
        h=r.uniform(.899,1.087)
        play(x,at,hull_touch(r,h),-4.78*k+r.uniform(-.6,.6))
        play(x,at+r.uniform(.0049,.0171),hull_touch(r,h*1.013),-4.91*k-6.17)
        at+=gap
        gap*=r.uniform(.468,.753)
    play(x,.208,stipple(r,.177,9,(1830.,6230.),.00261),-23.)
    return export(key,microspace(x,r,-19.),-10.,-22.,319.,.45,end=.028)

def gate_work(r,a):
    x=blank(.301)
    play(x,.009,lever_stop(r,9.07951,586.,.785,.51),-2.7)
    play(x,.014,drag(r,.078,.891),-7.7)
    play(x,.026,hull_touch(r,.968),-3.371)
    play(x,.049,click(r,21,.798,10510.,.073),-6.73)
    play(x,.086,detent(r,a,7,1.021,-2.14),-1.87)
    play(x,.103,lever_stop(r,18.62709,425.,.749,.69))
    play(x,.109,hull_touch(r,.831),-6.29)
    play(x,.136,sleeve(r,.106,.844,.25),-11.21)
    play(x,.147,dull(r,163.,.0081),-7.42)
    return setlevel(microspace(fade(x,end=.039),r,-22.3),-6.,7.)

def air_reload(r,x,name,idx,span):
    """Layer materials and secondary contacts specific to each airdrop weapon."""
    if name=='Shotgun':
        for k in range([2,4,3,2,2][idx]):
            when=span*r.uniform(.027+.101*k,.139+.167*k)
            play(x,when,hull_touch(r,r.uniform(.81,1.08)),-8.13-2.46*k)
        if idx==0:play(x,.036,lever_stop(r,13.34886,563.,.843,.4),-4.7)
        if idx==1:play(x,.031,drag(r,.184,.814),-3.)
        if idx==2:play(x,span*.262,click(r,6,.869),-6.73)
        if idx==3:play(x,.014,lever_stop(r,9.48773,447.,.812,.697),-2.1)
        if idx==4:play(x,.007,lever_stop(r,18.62703,441.,.746,.617),.81)
    elif name=='Bolt':
        play(x,.006,lever_stop(r,[15.36651,5.36198,9.07916,12.82551,8.28698][idx],538.,.923,.331),-4.61)
        if idx==1:
            play(x,span*.221,lever_stop(r,8.67936,581.,.966,.29),-8.64)
            play(x,span*.42,dull(r,168.,.0112),-2.69)
        if idx==2:
            play(x,span*.553,lever_stop(r,9.25393,681.,.927,.29),-5.74)
            play(x,span*.76,click(r,11,.754),-6.4)
        if idx==3:
            play(x,.035,drag(r,span*.386,.854),-5.237)
            play(x,span*.411,lever_stop(r,20.19669,447.,.849,.37),-2.843)
            play(x,span*.676,lever_stop(r,20.51568,506.,.869,.527),-3.79)

def mechanism(r,name,empty=False):
    a=ACTIONS[name]
    if name=='Shotgun':return gate_work(r,a)
    if name=='Bolt':return rifle_work(r,a,empty)
    x=blank(a.cycle+.17)
    metal=a.pitch
    main='LMG MG Cannon Coax'.split()
    if name in ('Tube','Pod'):
        play(x,.009,detent(r,a,25,.89,-.5),-.7)
        play(x,a.cycle*.72,click(r,21,metal),-6.2)
        return setlevel(fade(x,end=.029),-6.)
    # Link pickup and action movement sit behind the muzzle report.
    play(x,a.cycle*.092,click(r,int(r.choice([4,12,15,26])),metal*1.27),-3.7)
    play(x,a.cycle*.146,detent(r,a,a.rack,1.16,-5.),-2.7)
    play(x,a.cycle*.177,drag(r,max(.052,a.cycle*.74),metal),-9.4)
    play(x,max(.015,a.cycle*.894-.008),detent(r,a,a.settle,1.09,-1.8))
    if name in main:
        play(x,a.cycle*.44,click(r,23,.91*metal),-3.6)
        for i,k in enumerate(r.permutation([11,13,22,27,26])[:3]):
            at=a.cycle*(.91+i*.251)+r.uniform(0.,.008)
            play(x,at,click(r,int(k),metal*r.uniform(.98,1.42),11480.,.063),-7.-3.*i)
    if name=='Pistol':
        play(x,a.cycle*.885,click(r,int(r.choice([19,20,18])),1.08*metal,13800.),-1.6)
    return setlevel(fade(x,.0002,.034),-6.)

def reload_one(name,idx):
    key='GR'+name+str(idx)
    r=random(key)
    a=ACTIONS[name]
    h=a.pitch
    span=a.seconds*(RELOAD[idx+1]-RELOAD[idx])*.97
    secs=span+.075
    x=blank(secs)
    long=name in ('LMG','Tube')
    pistol=name=='Pistol'
    tube=name=='Tube'
    if idx==0:
        play(x,.0,detent(r,a,a.rack,1.03,-4.8))
        play(x,.021,click(r,27 if pistol else 0,h*1.071),-9.5)
        play(x,.004,sleeve(r,span,a.coat,.32),-10.6)
        play(x,span*.32,drag(r,span*.72,h,.89),-7.5 if long else -9.1)
        if long:play(x,span*.231,detent(r,a,11,.83,-2.8),-5.8)
    elif idx==1:
        play(x,0.,click(r,17 if pistol else 23,h),-2.1)
        play(x,.004,drag(r,span*.441,h),-2.9)
        play(x,span*.044,sleeve(r,span*.95,a.coat,.33),-1.6)
        play(x,span*.337,dull(r,142.*h,.012),-2.4)
        play(x,span*.478,sleeve(r,span*.478,1.2*a.coat,.67),-6.6)
        play(x,span*.748,click(r,13 if pistol else 24,h,7420.),-7.5)
        if long:
            play(x,span*.132,click(r,21,h*.858),-3.6)
            play(x,span*.36,spring(r,a.frame*.72,a.ring*1.59),-10.)
    elif idx==2:
        play(x,0.,sleeve(r,span,a.coat,.51),-6.4)
        play(x,span*.136,drag(r,span*.805,h),-3.3)
        play(x,span*.021,click(r,12 if pistol else 26,h),-4.)
        play(x,span*.57,click(r,13 if pistol else 35,h),-3.3)
        if name=='LMG':
            for j in range(4):play(x,span*(.21+j*.17),click(r,27,h*r.uniform(.84,1.2)),-7.2-j)
        elif tube:play(x,span*.41,dull(r,158.,.015),-1.6)
    elif idx==3:
        # The magazine seats here. The receiver kick in ArmPose is at 0.737.
        play(x,.0,detent(r,a,a.stop,.973,-.2,.174))
        play(x,.006,dull(r,175.*h,.008,.42),-3.1)
        play(x,.011,click(r,14 if pistol else 31,h*.91),-4.3)
        play(x,span*.047,sleeve(r,span*.83,a.coat,.46),-10.1)
        play(x,span*.22,click(r,15 if pistol else 26,h),-10.3)
        if long:play(x,.063,click(r,8 if tube else 7,h*.89),-6.3)
    else:
        play(x,.0,click(r,12 if pistol else 3,h),-2.8)
        play(x,.0,drag(r,max(.064,span*.34),h),-5.7)
        play(x,span*.257,detent(r,a,a.settle,.991,-1.8,.161))
        play(x,span*.277,click(r,18 if pistol else 11,h*1.11),-4.6)
        play(x,span*.193,sleeve(r,span*.74,a.coat,.39),-8.5)
        play(x,span*.715,dull(r,247.*h,.008),-12.1)
        if name=='LMG':play(x,span*.47,click(r,23,.943),-4.5)
        if tube:play(x,span*.282,spring(r,449.,.033),-5.)
    air_reload(r,x,name,idx,span)
    x=microspace(x,r,-20.)
    target=(-7.,-9.,-8.2,-4.,-4.6)[idx]
    rms_target=(-18.2,-20.3,-19.5,-15.5,-16.3)[idx]
    export(key,x,target,rms_target,74.,.45,end=.032)

def swap(name):
    key='GS'+name
    r=random(key)
    a=ACTIONS[name]
    x=blank(.497)
    play(x,.0,sleeve(r,.203,1.,.51),-2.3)
    play(x,.114,click(r,35,1.02),-8.8)
    play(x,.169,dull(r,131.,.0124),-4.1)
    play(x,.173,sleeve(r,.247,a.coat,.44))
    play(x,.228,click(r,12 if name=='Pistol' else 24,a.pitch),-4.7)
    play(x,.303,click(r,23,a.pitch,8370.),-6.3)
    play(x,.344,detent(r,a,a.rack,1.061,-.8),-2.1)
    play(x,.387,dull(r,147.*a.pitch,.011),-2.)
    if name=='Shotgun':
        play(x,.218,hull_touch(r,.91),-4.87)
        play(x,.267,hull_touch(r,.881),-8.37)
    if name=='Bolt':play(x,.326,lever_stop(r,9.48739,513.,.923,.29),-4.7)
    export(key,microspace(x,r),-8.3,-20.4,79.,.4)

def brass(v):
    key='GCase'+str(v)
    r=random(key)
    x=blank(.364+r.uniform(-.041,.039))
    scale=r.uniform(.969,1.045)
    base=r.uniform(3850.,4790.)
    at=0.
    interval=r.uniform(.085,.126)
    for i in range(5):
        h=scale*r.uniform(.96,1.04)
        freqs=[(.53*base*h,-8,.41),(base*h,0,1.0),(1.54*base*h,-3,.72),
               (2.12*base*h,-4,.64),(2.81*base*h,-9,.41)]
        ring=modes(r,.133,freqs,r.uniform(.011,.026),.019)
        knock=dull(r,1110.,.0024,.6)
        level=-5.7*i+r.uniform(-.85,.85)
        play(x,at,click(r,int(r.choice([4,11,15,26,27])),1.35*h,13600.,.048),level-4.7)
        play(x,at,setlevel(ring,-6.,4.),level)
        play(x,at,knock,level-5.)
        at+=interval
        interval*=r.uniform(.54,.79)
    export(key,microspace(x,r,-17.),-10.,-23.,498.,.47)

def bounce(v):
    key='GBounce'+str(v)
    r=random(key)
    x=blank(.281)
    pitch=r.uniform(.82,1.11)
    play(x,.0,dull(r,177.*pitch,.0094,.72),-.9)
    play(x,.003,spring(r,682.*pitch,.0214),-5.4)
    play(x,.004,click(r,23 if v%2 else 8,pitch*.798,9220.,.112),-3.4)
    play(x,.015,click(r,int(r.choice([13,15,24,28])),pitch*.91,8820.,.135),-7.6)
    play(x,.043,stipple(r,.117,8,(430,5210),.0025),-11.9)
    export(key,microspace(x,r,-17.),-5.5,-16.3,88.,.52)

def grenade():
    r=random('GPin')
    x=blank(.588)
    play(x,.0,sleeve(r,.214,.91),-2.3)
    play(x,.086,dull(r,219.,.01),-4.4)
    play(x,.123,click(r,13,.951),-4.7)
    play(x,.167,click(r,34,.989),-3.3)
    play(x,.218,click(r,11,1.082))
    play(x,.229,click(r,27,1.026),-2.8)
    play(x,.235,spring(r,3276.,.028),-6.6)
    play(x,.253,click(r,28,1.163),-4.2)
    play(x,.261,sleeve(r,.218,.87),-4.5)
    play(x,.418,sleeve(r,.163,1.074,.89),-3.4)
    export('GPin',microspace(x,r),-6.1,-19.,89.,.46)
    x=blank(.390)
    play(x,.0,sleeve(r,.196,1.117,.18),-2.6)
    play(x,.0,click(r,15,1.028))
    play(x,.006,spring(r,1382.,.018),-8.3)
    play(x,.061,click(r,32,1.11,7240.),-8.9)
    play(x,.148,sleeve(r,.218,.79,.43),-6.2)
    export('GThrow',microspace(x,r),-6.,-18.7,94.,.41)

def minor():
    for index in range(3):
        key='GDry'+str(index)
        r=random(key)
        x=blank(.171)
        play(x,.0,click(r,[0,3,12][index],1.054))
        play(x,.006,click(r,[13,15,27][index],.911),-2.8)
        play(x,.0025,dull(r,437.,.004),-6.3)
        play(x,.008,spring(r,821.,.012),-8.2)
        export(key,microspace(x,r),-8.6,-21.,162.,.42)
    for index in range(2):
        key='GAim'+str(index)
        r=random(key)
        x=blank(.266)
        play(x,0.,sleeve(r,.196,(.89,1.026)[index],(.43,.58)[index]))
        play(x,.043 if index else .136,click(r,35 if index else 26,.89,6800.),-6.)
        play(x,.114 if index else .158,dull(r,135.,.012),-3.)
        export(key,microspace(x,r),-13.,-24.9,82.,.35)

def build():
    for name in PORTABLE:
        for i in range(5):reload_one(name,i)
        swap(name)
    for i in range(4):brass(i);bounce(i)
    for i in range(3):hull_bounce(i)
    grenade()
    minor()
    print('Rendered 66 handling and interaction cues',flush=True)

if __name__=='__main__':build()
