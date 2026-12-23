"""Structural failure with an ordered load transfer and a long settling tail."""
from fractures import *

@dataclass(frozen=True)
class Rubble:
    length:float
    pitch:float
    fall:tuple
    glass:float
    beam:float
    steel:float
    register:float

# In the game the first wall heaps settle 410–1230 ms after failure. The
# central heaps follow roughly 380 ms later.
HOUSE=(
    Rubble(4.385,1.083,(.437,.684,1.113,1.402),.286,.162,.597,79.),
    Rubble(4.802, .971,(.531,.843,1.046,1.547),.159,.268,.368,71.),
    Rubble(5.263, .865,(.463,.762,1.208,1.573),.328,.115,.651,62.))

def slab(r,k,tone,base):
    """Large, uneven wave down a wall. Upper edges arrive after the toe."""
    x=blank(1.861)
    s=tone*r.uniform(.913,1.089)
    f=base*r.uniform(.957,1.123)
    layer(x,.0,track('block',BLOCK[2+k%2],.748,.486*s,72.,12100.,.002,.197),-7.8,29.)
    layer(x,.008,mass(r,f,.342,2.733),-7.3,36.)
    layer(x,.017,gas(r,.493,138.*s,.071,-2.61,.841),-9.2,46.)
    layer(x,.031,roll(r,1.119,.174,122.*s),-8.3,63.)
    y=track('fall',.011+.028*(k%3),1.481,s*.735,96.,11700.,.012,.326)
    layer(x,.025,envelope(y,.008,.072,.337,.927),-8.7,48.)
    y=track('drag',DRAG[k%7],.563,.747*s,173.,9470.,.019,.219)
    layer(x,.018,envelope(y,.014,.049,.153),-14.4,47.)
    for j in range(5):
        a=r.uniform(.037,.137)+.081*j
        p=r.uniform(.632,1.137)*s
        y=track('tumble',TUMBLE[(k+j)%4],.466,p,103.,13400.,.002,.218)
        layer(x,a,y,-10.6-j*1.691,19.)
        layer(x,a+.008,dull(r,182.*p,.021,.73),-11.-j*1.3,19.)
    layer(x,.125,rain(r,1.312,'stone',114,s,True),-13.2,23.)
    layer(x,.188,grit(r,k,1.461,s),-15.6,29.)
    return fade(x,.00018,.173)

def rubble(r,secs,k,tone):
    # Slower angular motion as material moves from a large slide to a loose
    # scatter. Use separate rocks, soil and pane contacts for each rebound.
    x=blank(secs)
    y=track('rocks',STONE[(k+3)%7],secs*.914,.473*tone,183.,14400.,.138,.657)
    layer(x,.034,envelope(y,.173,.434,.816),-8.6,47.)
    z=track('drag',DRAG[(k+5)%7],1.548,.628*tone,156.,10640.,.197,.651)
    layer(x,.014,envelope(z,.177,.296,.356),-11.1,53.)
    layer(x,.203,grit(r,k+3,1.853,.746*tone),-12.1,24.)
    layer(x,.061,rain(r,secs*.919,'stone',208,.893*tone,True),-11.4,23.)
    layer(x,.317,rain(r,secs*.721,'glass',53,.901*tone),-17.8,18.)
    for j in range(14):
        t=.084+secs*.814*((j+.17)/14.)**1.37+r.uniform(.0,.089)
        s=tone*r.uniform(.623,1.325)
        q=(j+k)%4
        gain=-8.-5.4*t+r.uniform(-4.,2.)
        a=track('block',BLOCK[q],.367,s,181.,11300.,.001,.151)
        layer(x,t,a,gain,19.)
        layer(x,t+.009,dull(r,r.uniform(193.,475.)*s,.012,.39),gain-1.6)
        b=track('tumble',TUMBLE[(q+1)%4],.277,s*1.16,413.,10900.,.001,.111)
        layer(x,t+.068,b,gain-2.7,11.)
    return fade(x,.026,.462)

def breakaway(k,r):
    h=HOUSE[k]
    s=h.pitch
    seconds=h.length
    x=blank(seconds)
    # Failure at the supports. A short pressure impulse precedes the sound
    # of the central mass descending.
    layer(x,.0,masonry(r,k,1.323,.813*s),-8.6,29.)
    layer(x,.007,mass(r,107.*s,.354,1.813),-10.1,31.)
    layer(x,.022,roll(r,1.127,.211,h.register*1.13),-12.4,59.)
    layer(x,.029,track('ply',PLY[k+1],.256,.571*s,234.,13100.,.001,.067),-10.1,13.)
    layer(x,h.beam,timber(r,k,1.514,.824*s),-10.4,24.)
    layer(x,h.glass,glass(r,k,1.773,.943*s),-13.1,27.)
    layer(x,h.steel,metal(r,k,1.847,.73*s),-14.4 if k!=1 else -11.9,32.)
    # Low pressure from the recorded brick building and open mine remains
    # separate from the sharp sounds of the supporting surfaces.
    z=track('factory',10.012,3.019,.929*s,41.,2910.,.011,.527)
    layer(x,h.fall[0]-.191,envelope(z,.107,.323,.789,.841),-9.7,77.)
    z=track('mine',.581+.379*k,2.859,.984*s,32.,311.,.261,.726)
    layer(x,.091,envelope(z,.349,.734,.577),-12.4,93.)
    layer(x,.031,mist(r,seconds*.83,62.,244.,.382,1.014,.686,1.914,11.),-14.7,143.)
    layer(x,.039,mist(r,seconds*.864,226.,917.,.337,.811,.611,2.37,17.),-16.2,87.)
    # Keep one very heavy slab on each fall, plus the neighboring walls.
    weight=((-10.4,-7.2,-11.3,-14.5),(-10.2,-9.6,-7.7,-13.7),(-10.6,-9.2,-7.5,-11.5))[k]
    for j,t in enumerate(h.fall):
        y=slab(r,k*4+j,s*(1.07-.084*j),h.register)
        layer(x,t,y,weight[j],41.)
    layer(x,h.fall[1]+.103,roll(r,1.726,.344,h.register*.89),-10.7,77.)
    layer(x,h.fall[2]+.066,gas(r,1.359,h.register,.244,-3.3,.951),-12.,94.)
    layer(x,h.fall[2]-.247,rubble(r,seconds-h.fall[2]+.195,k,s),-12.4,39.)
    y=track('fall',.135,2.812,r.uniform(.748,.94),148.,9300.,.141,.674)
    layer(x,h.fall[2]-.124,y,-12.1,54.)
    layer(x,h.fall[3]+.042,track('chime',CHIME[k*2],.91,.891*s,1140.,15100.,.017,.257),-20.4,22.)
    # A few isolated late pieces give a tangible sense of the remaining height.
    for j in range(5):
        t=seconds*(.537+j*.077)+r.uniform(-.146,.146)
        source=track('tumble',TUMBLE[(k+j)%4],.573,s*r.uniform(.612,1.22),214.,13700.,.001,.284)
        layer(x,t,source,-20.3-2.61*j,14.)
        if j==1:
            layer(x,t+.003,plate(r,393.,.044,.327),-23.7,12.)
    x=eq(x,(77.,1.4,.74),(243.,-1.6,.79),(904.,.64,.81),(3210.,1.28,.97),(7420.,-.64,.71))
    return fade(x,.00014,.309)

def collapse(k,far=False):
    key=('DDistant' if far else 'DCave')+str(k)
    r=random(key)
    idx=k+1 if far else k
    dry=breakaway(idx,r)
    secs=duration(dry)
    if far:
        y=color(dry,36.,2910.,3)
        y=eq(y,(102.,-1.1,.81),(287.,-.744,.771),(821.,1.76,.81))
        x=setlevel(y,-11.,63.)
        layer(x,.001,terrain(r,y,secs,1.153,True,True),-13.4,81.)
        a=track('factory',10.021,3.711,.947,41.,1740.,.041,.629)
        layer(x,.243,envelope(a,.063,.389,.812),-17.3,89.)
        layer(x,.071,vista(r,secs,.81,True),-23.6,61.)
        return master(key,x,-14.1,-2.91,36.,4540.,.001,.339,.714)
    x=setlevel(microspace(dry,r,-16.3,1.91),-9.7,53.)
    layer(x,.0,terrain(r,dry,secs,1.214,False,True),-18.7,71.)
    return master(key,x,-11.6,-2.38,34.,16400.,.00024,.314,.748)

if __name__=='__main__':
    for i in range(3):collapse(i)
    for i in range(2):collapse(i,True)
