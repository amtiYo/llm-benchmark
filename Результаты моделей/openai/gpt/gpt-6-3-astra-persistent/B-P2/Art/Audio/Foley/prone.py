"""One-shot prone, alternating elbow contacts and slides for ArmMotion.inl."""
from cargo import *

# One elbow per half turn of the walk phase. Full travel advances the phase
# by pi for each 46 cm. The two sides have slightly different releases.
GROUNDS=('Grit','Hard','Grass')
STANCE={'FProneDown':(.424,.34),'FProneUp':(.365,.29)}
STROKE=(.451,.457)
SLIDE=.78
KNEE=SLIDE*.16
PLANT=SLIDE*.831
HAND=(1.416,2.167,3.776,5.327,9.548,12.786,14.712,17.221,19.474,20.468,24.669)
SCUFF=(.486,1.148,1.808,2.515,3.168,3.878,4.522,5.215,5.909)
SLIP=(.279,1.034,3.217,4.799,6.17,7.873,8.207,9.514,10.113)
STEMS=(.313,1.308,3.118,4.284,5.182,6.122,7.04,8.826,10.367,12.437,15.211)

def events():
    for key,(secs,gain) in STANCE.items():yield key,secs,gain,'stance'
    for i,seconds in enumerate(STROKE):
        for surf in GROUNDS:
            yield 'FCrawl'+surf+str(i),seconds,.24,'crawl'
            yield 'FSlide'+surf+str(i),SLIDE,.41,'slide'

def elbow(r,index,pitch=1.,force=1.):
    """The elbow sinks into the folded cuff and transfers weight to the chest."""
    section=HAND[index%len(HAND)]
    pitch*=r.uniform(.981,1.021)
    x=blank(.293)
    a=track('crawl',section,.257,pitch*1.14,108.,4810.,.001,.059)
    a=eq(a,(172.,-3.1,.891),(468.,1.61,.812),(1230.,-2.7,.911))
    layer(x,.001,a,-6.1,13.)
    layer(x,.006,dull(r,197.*pitch,.00991*force,.247),-13.4)
    layer(x,.003,strap(r,.141,.773*pitch,.321,index+4),-12.14)
    layer(x,.028,cloth_rub(r,.202,pitch),-15.)
    return fade(x,.0014,.032)

def cloth_rub(r,secs,pitch=1.):
    # A short run of ripstop moving past soft suede. Keep texture in the highs.
    t=clock(secs)/secs
    nap=grain(r,secs,329.*pitch,1281.*pitch,2)
    nap+=.506*grain(r,secs,1127.*pitch,7940.*pitch,2)*drift(r,secs,327.,3.2)
    nap*=drift(r,secs,64.,2.71)*ease(t,.0,.19)*ease(t,1.,.43)
    return fade(nap,.004,.046)

def change(flat):
    key='FProneDown' if flat else 'FProneUp';r=random(key)
    secs=STANCE[key][0]
    x=blank(secs)
    if flat:
        layer(x,.0,strap(r,.234,.819,.453,11),-8.28)
        layer(x,.013,track('coat',6.119,.197,.914,284.,11980.,.022,.051),-10.72)
        layer(x,.071,links(r,.943,.674,.156),-14.27)
        layer(x,.111,dull(r,193.,.0141,.193),-13.39)
        layer(x,.126,elbow(r,8,.868,1.12),-11.21)
        layer(x,.143,carry(r,1,.62),-11.07)
        layer(x,.177,shoe_drag(2,.791,.137),-16.422)
        layer(x,.219,elbow(r,1,.961,1.33),-7.9)
        layer(x,.249,mass(r,106.,.168,1.28),-9.16,25.)
        layer(x,.265,track('ground',.441,.127,.887,213.,8390.,.007,.043),-12.47,11.)
        layer(x,.278,strap(r,.141,.931,.328,7),-7.962)
        layer(x,.314,links(r,.823,.317,.103),-12.44,11.)
        layer(x,.331,click(r,31,.883,7910.,.067),-18.46)
        return master(key,microspace(x,r,-20.3),-16.31,-3.93,77.,14400.,.001,.031,.51)
    layer(x,.001,elbow(r,6,1.04,.93),-8.134)
    layer(x,.0,strap(r,.146,.966,.481,5),-9.56)
    layer(x,.022,links(r,.883,.631,.145),-12.49)
    layer(x,.078,track('fabric',4.234,.23,.88,219.,12460.,.017,.082),-8.7)
    layer(x,.093,cloth_rub(r,.223,1.149),-12.62)
    layer(x,.132,strap(r,.215,1.107,.523,2),-7.871)
    layer(x,.167,shoe_drag(1,.776,.127),-12.38)
    layer(x,.202,links(r,.914,.569,.136),-15.31)
    layer(x,.241,dull(r,169.,.01161,.223),-10.37)
    layer(x,.267,track('earth',EARTH[4],.094,1.079,117.,8360.,.0009,.03),-13.61)
    layer(x,.283,click(r,0,1.016,6110.,.084),-16.882)
    return master(key,microspace(x,r,-21.6),-17.24,-3.96,89.,14570.,.0009,.027,.483)

def shoe_drag(index,pitch,secs=.184):
    i=index%len(SCUFF)
    src=track('shoe',SCUFF[i],secs,pitch,329.,12510.,.002,.036)
    # Dampen the pitched sole squeak, hold on to the granular masonry surface.
    return eq(src,(780.,-2.8,.66),(1461.,-3.21,.69),(3773.,-1.6,.89),(6742.,2.1,1.06))

def glaze(x,secs):
    # Keep sustained friction from being dominated by a single bright grain.
    n=count(.043)
    env=uniform_filter1d(x*x,n,mode='nearest')
    floor=rms(x)**2
    x*=np.clip((floor/np.maximum(env,1.e-14))**.243,.359,1.733)
    return fade(x,.003,min(.069,.197*secs))

def texture(r,surf,secs,pitch,start):
    """Reassemble a non-repeating, changing-speed contact from clean short
    interior portions. The impact and the recovery shoe are separate voices.
    """
    span=secs*1.554+.164
    x=blank(span)
    if surf=='Grit':
        q=track('gravel',SLIP[start%len(SLIP)],span,.866*pitch,331.,13500.,.009,.073)
        layer(x,0.,glaze(q,span),-7.83)
        a=track('ground',1.477 if start%2 else 1.519,.401,.884*pitch,291.,14310.,.013,.083)
        layer(x,.039,a,-10.51)
        layer(x,.121,track('pebble',CRUSH[(start+3)%6]+.031,.221,.893,618.,12100.,.011,.044),-9.621)
        layer(x,.264,crust(r,.271,.82,69),-12.16)
        for t in np.arange(.0,span,.177):
            i=(start+int(t/.177)+1)%len(GRIT)
            q=track('grit',GRIT[i]+r.uniform(.027,.058),.301,r.uniform(.748,1.13),248.,10110.,.032,.128)
            layer(x,t,q,r.uniform(-12.31,-9.6))
    elif surf=='Grass':
        q=track('brush',STEMS[start%len(STEMS)],span,pitch*.826,316.,14100.,.019,.051)
        layer(x,.0,glaze(q,span),-6.84)
        q=track('brush',STEMS[(start+3)%len(STEMS)],span,pitch*1.134,1641.,14900.,.047,.063)
        layer(x,.027,glaze(q,span),-10.37)
        for j,t in enumerate(np.arange(.0,span,.204)):
            q=track('grass',GRASS[(start+j)%6]+r.uniform(.016,.043),.266,r.uniform(.79,1.11),251.,11990.,.039,.089)
            layer(x,t,q,r.uniform(-11.74,-8.963))
            layer(x,t+.038,dust(r,.146,1.073),r.uniform(-23.1,-19.3))
    else:
        for j,t in enumerate(np.arange(-.028,span,.074)):
            i=(start+4*j)%len(SCUFF)
            src=shoe_drag(i,.713*r.uniform(.845,1.294),.157)
            a=r.uniform(.015,.056)
            z=snip(src,a,.127,.046,.017)
            layer(x,t,z,-7.41+r.uniform(-1.6,1.146),17.)
        layer(x,.0,track('coat',NYLON[start%len(NYLON)],span,.743*pitch,329.,11570.,.009,.074),-9.162)
        layer(x,.041,grain(r,span,333.,1240.,2)*drift(r,span,57.,2.1),-13.72)
        layer(x,.086,grain(r,span,2131.,8090.,2)*drift(r,span,103.,2.9),-12.34)
    # With friction the average pitch falls. Brief judder follows the same
    # floor irregularities as the camera and wrists in ArmMotion.
    t=clock(secs)/secs
    speed=pitch*(1.217-.489*ease(t,.07,.927)+.037*np.sin(23.41*t+start)+.0137*np.sin(138.7*t))
    q=np.cumsum(speed)
    assert q[-1]<len(x)
    sweep=np.interp(q,np.arange(len(x)),glaze(x,span))
    load=ease(t,.0,.073)*ease(t,1.,.813)
    if secs>.491:
        phase=(t*secs+.072)/SLIDE
        judder=np.sin(56.13*phase-.67)+.53*np.sin(89.14*phase+.38)
        load*=amp(1.02*judder+.64*np.sin(17.67*phase+.22))
    else:
        load*=amp(1.38*np.sin(8.389*t+.39*start))
    load*=amp(-4.4*t)
    return fade(glaze(sweep,secs)*load,.002,.033)

def press(r,surf,k,pitch,force=1.):
    x=blank(.211)
    if surf=='Hard':
        layer(x,.0,track('stone',HARD[k%6],.168,.892*pitch,114.,13360.,.001,.039),-6.1)
        layer(x,.011,shoe_drag(k+3,.813*pitch,.138),-9.8)
        layer(x,.002,dull(r,317.*pitch,.0093,.722),-11.821)
        layer(x,.004,crust(r,.12,1.12,26),-18.55)
    elif surf=='Grit':
        layer(x,.002,track('grit',GRIT[k%4],.202,pitch*.936,97.,14100.,.00081,.039),-6.89)
        layer(x,.006,track('pebble',CRUSH[(k+3)%6],.175,pitch*1.12,394.,14680.,.001,.054),-7.19)
        layer(x,.008,crust(r,.172,.923,73),-9.45)
        layer(x,.016,dust(r,.139,.863),-14.78)
    else:
        layer(x,.003,track('earth',EARTH[k%6],.191,pitch*.843,99.,12140.,.001,.056),-7.08)
        layer(x,.004,track('grass',GRASS[(k+2)%6],.189,pitch*1.131,221.,14970.,.001,.054),-6.84)
        layer(x,.013,track('brush',STEMS[(k+7)%len(STEMS)],.173,pitch,301.,14380.,.017,.053),-11.31)
        layer(x,.029,crust(r,.125,.872,27),-16.13)
    layer(x,.004,dull(r,198.*pitch,.0123*force,.198),-9.33)
    return fade(x,.00053,.037)

def character(r,x,surf,n,v,slide_motion):
    """Individual contact sounds ahead of the distributed friction bed."""
    if slide_motion:
        a,b,c=.159,.369,.489
    else:
        a,b,c=.037,.123,.241
    if surf=='Grit':
        q=track('pebble',CRUSH[(n+3)%6]+.009,.187,.938*v,173.,13211.,.0041,.077)
        layer(x,a,q,-8.7,12.)
        layer(x,b,crust(r,.117,.834*v,28),-10.95,9.)
        layer(x,c,track('gravel',SLIP[n]+.147,.177,1.138*v,438.,13866.,.011,.053),-13.27)
        # Isolated stone strikes with more air between them as the slide ends.
        for j in range(7 if slide_motion else 4):
            t=b+r.uniform(-.041,.039)+(j/7.)**1.31*(.369 if slide_motion else .178)
            note=v*r.uniform(719.,1933.)
            stone=modes(r,.039,[(note,0.,.61),(2.431*note,-1.7,.74),(4.331*note,-4.6,.396)],.0058)
            stone+=.37*grain(r,.039,918.,10890.)*np.exp(-clock(.039)/.00174)
            layer(x,t,stone,r.uniform(-17.5,-11.15)-.61*j,3.)
    elif surf=='Grass':
        q=track('brush',STEMS[(n+2)%len(STEMS)],.237,1.191*v,1842.,13061.,.013,.071)
        layer(x,a,q,-9.821,13.)
        layer(x,b,track('grass',GRASS[(n+3)%6],.174,.817*v,121.,13330.,.003,.071),-9.4)
        layer(x,c,track('brush',STEMS[n+1],.186,.881*v,971.,13370.,.016,.057),-12.5)
        for t in (a+.037,b+.026,c-.041):
            dry=stipple(r,.057,7,(2156.,12120.),.00131)
            layer(x,t,dry,r.uniform(-18.,-13.),7.)
    else:
        q=shoe_drag(n+3,.709*v,.168)
        layer(x,a,q,-7.77,14.)
        layer(x,b,shoe_drag(6+n%3,.621*v,.181),-10.38)
        layer(x,c,shoe_drag(n+4,.816*v,.135),-13.37)
        layer(x,b+.031,click(r,28,.791*v,6501.,.046),-14.44,6.)
        layer(x,a+.025,dull(r,311.*v,.0067,.741),-9.411,7.)

def weight(x,surf,slide_motion):
    # Pressure is concentrated on the first limb. Recovery leaves quieter gaps
    # as the second hand or the leading boot comes around.
    t=clock(duration(x))
    if slide_motion:
        tt=[0.,.032,.065,.09,.11,.119,.162,.213,.276,.329,.451,.52,.587,.622,.645,.681,.749,.78]
        lv=[-4.,-1.,-4.1,-9.6,-7.2,1.,.83,-1.47,-2.4,.11,-1.52,-3.11,-7.6,-14.,2.71,2.4,-5.,-13.]
    else:
        tt=[0.,.009,.017,.031,.079,.153,.177,.212,.253,.277,.292,.321,.381,.448]
        lv=[-5.,-.2,4.7,3.8,-1.01,-1.8,-2.63,-6.5,-4.1,1.4,1.8,-4.32,-8.9,-12.]
    y=x*amp(np.interp(t,tt,lv))
    if surf=='Hard':return eq(y,(261.,1.61,.741),(916.,-2.37,1.),(2657.,2.63,1.13),(8383.,-4.96,.713))
    if surf=='Grass':return eq(y,(351.,-1.11,1.),(951.,1.83,.937),(2394.,-1.77,.841),(7150.,-2.134,.84))
    return eq(y,(314.,-1.67,.879),(697.,-1.83,.816),(2413.,1.39,.81),(6837.,2.176,1.137))

def stroke(surf,i):
    key='FCrawl'+surf+str(i);r=random(key)
    s=STROKE[i]
    n=2*GROUNDS.index(surf)+i
    v=r.uniform(.963,1.086)
    x=blank(s)
    layer(x,.0,strap(r,.138,.913*v,.326,n+2),-9.69)
    layer(x,.001,elbow(r,n+1,.94*v),-7.4)
    layer(x,.008,press(r,surf,n+2,v),-8.4)
    layer(x,.023,links(r,.876*v,.396,.118),-17.54,11.)
    layer(x,.033,texture(r,surf,.292,.886*v,n+2),-12.2)
    layer(x,.096,cloth_rub(r,.257,v*.93),-16.363)
    layer(x,.146,strap(r,.217,.714*v,.674,n+7),-10.9)
    layer(x,.196,track('fabric',COTTON[n+3],.196,v*.941,367.,13190.,.028,.042),-12.08)
    layer(x,.249,dull(r,144.*v,.0163,.114),-16.194)
    layer(x,.264,press(r,surf,n+3,v*1.132,.773),-14.49)
    layer(x,.302,click(r,(26,13,35)[GROUNDS.index(surf)],v*.844,5580.,.063),-20.28)
    layer(x,.323,strap(r,.113,1.193*v,.35,n+4),-16.833)
    character(r,x,surf,n,v,False)
    x=weight(x,surf,False)
    room={'Grit':-21.141,'Hard':-18.13,'Grass':-24.1}[surf]
    return master(key,microspace(x,r,room),-17.32,-3.93,83.,15140.,.00072,.034,.427)

def slide(surf,i):
    key='FSlide'+surf+str(i);r=random(key)
    s=SLIDE
    n=GROUNDS.index(surf)*2+i
    v=r.uniform(.966,1.048)
    x=blank(s)
    # Initial heel turn. Leave room for the sharp knee contact at 16 percent.
    layer(x,.0,strap(r,.146,.893*v,.52,n+3),-10.39)
    layer(x,.012,shoe_drag(n+2,.949*v,.129),-10.77 if surf=='Hard' else -16.9)
    layer(x,.008,track('coat',NYLON[n+6],.157,v*.987,171.,11480.,.006,.032),-12.54)
    layer(x,.041,links(r,1.03*v,.68,.146),-14.918,11.)
    layer(x,.053,press(r,surf,n+4,v),-14.172)
    layer(x,KNEE-.017,elbow(r,n+3,.839*v,1.17),-9.47)
    layer(x,KNEE-.01,press(r,surf,n,v*.951,1.126),-6.13)
    layer(x,KNEE-.004,mass(r,111.*v,.227,1.129),-8.13,22.)
    layer(x,KNEE+.027,links(r,.864*v,.733,.168),-13.41)
    layer(x,KNEE+.059,strap(r,.288,.72*v,.551,n+8),-12.38)
    # Sustained scrape loses speed and sheds fine grains toward the end.
    layer(x,.072,texture(r,surf,.629,1.033*v,n+1),-9.87,25.)
    layer(x,.114,texture(r,surf,.514,.783*v,n+5),-18.189,23.)
    layer(x,.146,cloth_rub(r,.437,.894*v),-16.71)
    layer(x,.177,strap(r,.372,.824*v,.426,n+1),-13.17)
    layer(x,.204,track('fabric',COTTON[n+2],.371,v*.94,287.,13760.,.077,.113),-17.7)
    layer(x,.289,dull(r,169.*v,.0228,.37),-16.262)
    layer(x,.331,links(r,.752*v,.477,.144),-17.684)
    layer(x,.416,dust(r,.198,.718*v),-15.612)
    layer(x,.469,strap(r,.224,.799*v,.617,n+1),-11.823)
    layer(x,.527,links(r,.786*v,.649,.164),-15.112)
    # The boot catches, the torso rises and the loose straps settle.
    layer(x,PLANT-.041,shoe_drag(n,.822*v,.137),-12.14 if surf=='Hard' else -17.31)
    layer(x,PLANT-.013,press(r,surf,n+1,.923*v,.926),-9.782)
    layer(x,PLANT-.005,mass(r,121.*v,.151,.799),-13.74,21.)
    layer(x,PLANT+.007,strap(r,.117,.923*v,.413,n+3),-10.937)
    layer(x,PLANT+.029,click(r,13 if i else 35,.846*v,7750.,.077),-19.32)
    character(r,x,surf,n,v,True)
    x=weight(x,surf,True)
    room={'Grit':-19.7,'Hard':-16.53,'Grass':-23.411}[surf]
    return master(key,microspace(x,r,room),-14.891,-3.52,67.,15140.,.00081,.032,.607)

def build():
    change(False)
    change(True)
    for surface in GROUNDS:
        for i in range(2):
            stroke(surface,i)
            slide(surface,i)

if __name__=='__main__':build()
