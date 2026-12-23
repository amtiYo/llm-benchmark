"""Near and distant main-gun reports. The crew position receives the recoil
stroke and a short series of breech contacts. Field shots carry only the air.
"""
from cairn import alloy,plate,valve,dull,click,drag,wet,one
from console import *

CLOSE=2.819
FIELD=3.276
NEAR_GAIN=.62
FAR_GAIN=.50

def impulse(r,index):
    """The first few milliseconds carry a narrow crack and a much broader
    positive pressure lobe. The opposed bank of reflections hangs below it.
    """
    s=.614
    x=blank(s)
    pitch=r.uniform(.913,1.036)
    # Clean field transients. Avoid using the clipped starts of the long takes.
    key,at=[('muzzle1',.00127),('gun',.00091),('muzzle2',.00796),('gun',.00069)][index%4]
    speed=pitch*(.964 if index%4!=3 else .834)
    burn=grab(key,at,.294,speed,98.,14900.,.000097,.107)
    t=np.arange(len(burn))/RATE
    burn*=.64*np.exp(-t/.0339)+.36*np.exp(-t/.171)
    burn=eq(burn,(312.,-1.742,.784),(931.,1.35,.94),(3170.,2.183,1.01))
    play(x,.00018,setlevel(burn,-10.81,12.))
    strip=grab('muzzle2' if key!='muzzle2' else 'muzzle1',.0036,.121,1.131*pitch,1690.,14400.,.000092,.056)
    tt=np.arange(len(strip))/RATE
    strip*=np.exp(-tt/.0213)
    play(x,.00041,setlevel(strip,-16.01,7.))
    # Leading shock, reflected pressure and the high tearing transient in the air.
    primary=shock(r,r.uniform(.000724,.001024),.000073,.136)
    play(x,.000073,setlevel(primary,-9.17,3.8))
    play(x,.00058,setlevel(shock(r,.000271,.00005,.327),-10.17,2.4))
    play(x,.00224,setlevel(shock(r,.002514,.000217,.101),-13.77,8.4))
    upper=gas(r,.177,1548.,.0119,-5.7,.814)
    play(x,.00056,setlevel(upper,-15.06,8.))
    air=gas(r,.417,331.,.034,-3.67,.811)
    play(x,.00107,setlevel(air,-14.64,17.))
    # Exhaust and driver-side microphone. This longer pulse throws the lower
    # chamber resonance forward and leaves space above for the sharp attack.
    amount=r.uniform(.927,1.057)
    play(x,.00384,setlevel(mass(r,68.53*amount,.394,1.961),-11.92,16.))
    play(x,.00841,setlevel(gas(r,.46,131.,.033,-3.43,.791),-14.65,29.))
    play(x,.01143,setlevel(roll(r,.569,.087,103.),-15.939,37.))
    # A primary ground return and the brighter secondary reflection across the glacis.
    play(x,r.uniform(.011,.016),setlevel(mass(r,108.*amount,.313,1.314),-14.362,16.))
    play(x,r.uniform(.013,.019),setlevel(gas(r,.271,921.,.0168,-5.41,.671),-18.67,13.))
    play(x,.022,setlevel(gas(r,.313,269.,.0387,-2.36,.812),-17.341,16.))
    play(x,.036,setlevel(roll(r,.525,.114,76.),-17.04,46.))
    # A second clean field angle gives the leading edge its upper bark.
    clean='muzzle1' if key!='muzzle1' else 'gun'
    initial=grab(clean,.00176,.163,speed*.873,147.,11900.,.000113,.067)
    initial*=np.exp(-np.arange(len(initial))/(RATE*.0347))
    play(x,.00091,setlevel(initial,-14.74,9.))
    play(x,.0091,setlevel(mass(r,62.*amount,.278,2.117),-13.711,23.))
    play(x,.0231,setlevel(gas(r,.347,157.,.034,-7.12,.931),-14.639,31.))
    x=eq(x,(57.,2.321,.883),(128.,1.82,.991),(396.,-1.761,.849),(2290.,1.161,.78))
    return setlevel(fade(x,.000041,.071),-9.16,19.)

def field_mics(r,index,s,far):
    """Separate the distant returns and the closer, sharper reflected bands.
    The MP3s contain clipped front edges. Only isolated late portions of
    those takes are used here, filtered under the independently made shot.
    """
    x=blank(s)
    speed=r.uniform(.784,.947)*(.917 if far else 1.)
    # Recover the long field returns from three distinct outdoor shots. The
    # main takes begin at 0, 3.488 and 8.589 s and have sharp edits between them.
    at,span=[(1.432,1.744),(5.767,2.277),(9.641,1.211)][index%3]
    outside=grab('battery',at,min(span/speed,s-.271),speed,48.,3640. if far else 5480.,.047,.374)
    t=np.arange(len(outside))/RATE
    outside*=np.exp(-t/(.897 if far else .643))
    play(x,.217 if far else .118,setlevel(outside,-10.672,51.))
    # A second group reaches the lee side in two wide packets.
    at,span=[(5.533,2.171),(9.68,1.21),(1.623,1.42)][index%3]
    pitch=.732*speed
    distant=grab('battery',at,min(span/pitch,s-.641),pitch,43.,896.,.131,.471)
    t=np.arange(len(distant))/RATE
    distant*=np.exp(-t/.694)
    play(x,.573 if far else .419,setlevel(distant,-14.537,63.))
    delayed=grab('blast',.142,.497/speed,speed,114.,3170.,.011,.168)
    play(x,.042,setlevel(delayed,-8.137,29.))
    suffix='muzzle1' if index%2 else 'gun'
    boom=grab(suffix,.077,.868/speed,speed,236.,6270. if far else 9960.,.023,.21)
    t=np.arange(len(boom))/RATE
    boom*=np.exp(-t/.448)
    play(x,.037,setlevel(boom,-7.346,27.))
    floor=roll(r,min(s-.07,2.489),.391 if far else .278,108. if far else 124.)
    play(x,.081,setlevel(floor,-8.849,41.))
    # The long-canyon band falls away last, with no distinct false second shot.
    rumble=roll(r,s-.764,.497,93.)
    t=np.arange(len(rumble))/RATE
    play(x,.704,setlevel(rumble*ease(t,.0,.227),-17.491,66.))
    return fade(x,.004,.377)

def broadside(r,index):
    """Pressure reflected off the ground lifts the first rolling return.
    A second microphone contributes irregular movement above this band.
    """
    s=1.327
    x=blank(s)
    t=clock(s)
    pulse=roll(r,s,.157,r.uniform(84.,103.))
    pulse*=ease(t,.029,.081)*drift(r,s,12.,1.16)
    play(x,.016,setlevel(pulse,-20.35,43.))
    donor='gun' if index%2 else 'muzzle1'
    rate=r.uniform(.796,.956)
    z=grab(donor,.043,.846/rate,rate,147.,7370.,.057,.211)
    tt=np.arange(len(z))/RATE
    z*=np.exp(-tt/.647)
    play(x,.053,setlevel(z,(-20.81,-23.54,-19.74,-22.17)[index%4],43.))
    return fade(x,.01,.17)

def rig(r):
    """Recoiling barrel sleeve, recovery, latch, then two low chassis rattles."""
    x=blank(1.737)
    play(x,.001,plate(r,172.,.059,.341),-5.3)
    play(x,.003,alloy(r,17,.612,237.,8910.,.264),-4.81)
    play(x,.018,plate(r,96.,.101,.572),-4.11)
    play(x,.051,dull(r,94.,.023,.614),-1.761)
    play(x,.074,drag(r,.416,.686,.621),-5.07)
    play(x,.087,valve(r,.318,.017,.737),-6.17)
    play(x,.104,alloy(r,26,.498,184.,6670.,.253),-5.43)
    play(x,.136,click(r,12,.667,7140.),-7.81)
    play(x,.173,alloy(r,2,.459,99.,6200.,.34),-3.63)
    play(x,.206,dull(r,116.,.024,.433),-2.37)
    play(x,.219,plate(r,181.,.079,.514),-3.92)
    play(x,.273,alloy(r,25,.569,204.,8010.,.241),-5.31)
    # Recuperator and retained hardware articulate beneath the outdoor return.
    play(x,.381,valve(r,.357,.087,.777),-9.74)
    play(x,.446,drag(r,.198,.693,.683),-8.37)
    play(x,.511,alloy(r,6,.551,297.,8100.,.231),-3.04)
    play(x,.527,click(r,29,.642,7980.),-5.93)
    play(x,.535,plate(r,212.,.049,.366),-6.037)
    play(x,.586,alloy(r,18,.579,177.,5810.,.367),-4.79)
    play(x,.694,dull(r,78.,.026,.573),-3.93)
    play(x,.716,plate(r,108.,.097,.561),-6.046)
    play(x,.723,alloy(r,11,.654,193.,6430.,.241),-4.93)
    play(x,.849,alloy(r,28,.613,159.,7210.,.286),-8.47)
    play(x,.954,click(r,18,.497,6780.),-9.23)
    play(x,1.096,alloy(r,7,.59,171.,3740.,.194),-11.17)
    return wet(r,fade(x,.00023,.094),1.43)

def fire(index,far=False):
    key=('GFTank' if far else 'GTank')+str(index)
    r=random(key)
    s=FIELD if far else CLOSE
    x=blank(s)
    shot=impulse(r,index+(4 if far else 0))
    if far:
        direct=color(shot,43.,3870.,3)
        direct=eq(direct,(89.,-2.136,.782),(664.,1.238,.712),(2440.,-1.744,.621))
        play(x,.00019,setlevel(direct,-10.43,23.))
        x+=resound(shot,r,s,-17.28,1.649,1.513,True)
        x+=setlevel(field_mics(r,index,s,True),-15.73,38.)
        x=eq(x,(69.,1.271,.881),(318.,1.114,.637),(825.,.831,.931))
        return one(key,x,-12.07,-3.03,39.,8130.,.00011,.201,.679)
    play(x,.0,shot)
    # Vary the angular spread and prominence of ground returns between takes.
    x+=resound(shot,r,s,-22.17,(1.283,1.283,1.19,1.283)[index%4],1.618)
    x+=setlevel(field_mics(r,index,s,False),-23.12,32.)
    play(x,.0,setlevel(rig(r),-24.52,13.))
    play(x,.0,broadside(r,index),(-.38,-9.41,1.12,-.272)[index%4])
    x=eq(x,(63.,2.547,.947),(123.,1.38,1.31),(412.,-1.451,.731),(2470.,1.572,.847),(6940.,-.983,.863))
    return one(key,x,-7.571,-2.07,29.3,17210.,.000076,.173,.89)

def build():
    for index in range(4):fire(index)
    for index in range(2):fire(index,True)
    print('Rendered six main-gun reports',flush=True)

if __name__=='__main__':build()
