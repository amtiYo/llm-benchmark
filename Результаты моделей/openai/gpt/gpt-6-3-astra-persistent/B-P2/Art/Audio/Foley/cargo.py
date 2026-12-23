"""Loose gear, brush, jumps, a clamber and the ladder."""
from strides import *

# Alternate the two cloth layers independently. These positions are chosen for broad
# textile friction, without any hook-and-loop closure or hard button clicks.
NYLON=(.063,.304,1.121,1.394,2.733,3.012,3.316,3.771,5.668,6.127,6.335,6.691,8.392,8.927)
COTTON=(.477,.809,1.172,2.157,2.429,2.717,4.244,4.562,4.854,5.147,6.349,6.963,7.308,7.776)
FOLIAGE=(1.433,3.198,4.487,5.991,7.157,9.023,11.832,12.779,14.023,15.419,16.199)

def strap(r,secs=.203,pitch=.87,rise=.34,number=-1):
    """A woven shell sliding against padding. Preserve the cleaner high yarn
    sounds while suppressing low wind from the jacket recording.
    """
    s=pitch*r.uniform(.953,1.067)
    i=number%len(NYLON) if number>=0 else r.integers(0,len(NYLON))
    a=track('coat',NYLON[i],secs,s*1.032,237.,10500.,.002,.021)
    b=track('fabric',COTTON[(i*3+2)%len(COTTON)],secs,s*.882,561.,13600.,.003,.014)
    x=blank(secs)
    layer(x,.0,a,-7.3)
    layer(x,.001,b,-8.)
    layer(x,.0,sleeve(r,secs,s,rise,.64),-9.)
    z=clock(secs)/secs
    x*=ease(z,0.,rise)**.56*ease(z,1.,min(.873,rise+.016))**.61
    return eq(x,(3890.,-1.6,.68),(1180.,.77,.75))

def links(r,weight=.93,loose=.57,secs=.179):
    """Three small contacts from a hanging ring, buckle and magazine pouch.
    Independent onset times avoid constant jingling on a fast run.
    """
    f=r.uniform(.953,1.047)*weight
    x=blank(secs)
    small=(0,1,3,4,12,13,16,19,23,26,27,30,31,35)
    rate=1.09*f
    layer(x,.001,click(r,int(r.choice(small)),rate,7910.,.072),-6.,7.)
    layer(x,.003,dull(r,309.*f,.0047,.46),-7.5,8.)
    layer(x,.006,spring(r,1420.*f,.0072),-17.,6.)
    j=r.uniform(.018,.049)
    layer(x,j,click(r,int(r.choice(small)),rate*.86,5700.,.083),-9.3+db(loose),6.)
    layer(x,j+.004,dull(r,432.*f,.0062,.34),-8.6+db(loose),8.)
    layer(x,j+r.uniform(.026,.077),click(r,int(r.choice(small)),rate*1.176,10200.,.058),-13.6+db(loose),7.)
    if r.random()<.54:
        layer(x,j+.018,spring(r,1731.*f,.0107,.119),-16.+db(loose),4.)
    return fade(x,.00053,.038)

def carry(r,i,amount=1.):
    x=blank(.277)
    s=r.uniform(.95,1.062)
    rise=(.171,.119,.234,.195)[i%4]
    layer(x,.0,strap(r,.173,.913*s,rise,i*3),-6.2)
    layer(x,r.uniform(.011,.042),dull(r,189.*s,.015,.25),r.uniform(-12.,-8.3))
    layer(x,r.uniform(.039,.071),links(r,.876*s,.81),r.uniform(-13.5,-9.6)+db(amount),9.)
    layer(x,r.uniform(.119,.155),strap(r,.113,.975*s,.33,i*3+1),r.uniform(-16.,-13.1))
    return fade(x,.0013,.032)

def kit(k):
    key='FKit'+str(k)
    r=random(key)
    x=carry(r,k)
    return master(key,microspace(x,r,-23.),-18.2,-4.,126.,11300.,.0009,.03)

def jump(k):
    key='FJump'+str(k)
    r=random(key)
    x=blank(.452)
    s=r.uniform(.946,1.053)
    layer(x,.0,track('earth',LOOSE[2*k]+.006,.17,1.164*s,92.,12300.,.001,.055),-8.8)
    layer(x,.004,boot(r,125.*s,.69,1.23),-8.)
    layer(x,.027,dust(r,.122,1.092),-12.4)
    layer(x,.026,strap(r,.292,.82*s,.44,k+6),-6.8)
    layer(x,.069,gas(r,.227,157.*s,.055,-2.1,.81),-13.)
    layer(x,.078,links(r,.891*s,.866),-12.4)
    layer(x,.172,strap(r,.241,1.139*s,.36,9+k),-11.3)
    layer(x,.216,click(r,(1,25,5)[k],.831*s,5320.,.131),-16.2,8.)
    return master(key,microspace(x,r,-20.),-16.7,-3.6,61.)

def land(k):
    key='FLand'+str(k)
    r=random(key)
    x=blank(.568)
    s=r.uniform(.936,1.074)
    # This layer is independent of the surface at the feet. It reacts first
    # to the player's mass, then the pack and last the shoulder sling.
    layer(x,.004,mass(r,96.*s,.227,1.79),-6.)
    layer(x,.011,dull(r,196.*s,.021,.47),-8.2)
    layer(x,.012,strap(r,.182,.753*s,.227,2*k),-10.7)
    j=r.uniform(.038,.076)
    layer(x,j,mass(r,138.*s,.183,1.3),-9.5)
    layer(x,j+.008,links(r,.718*s,.92),-8.9)
    layer(x,j+.011,dull(r,265.*s,.013,.59),-10.5)
    layer(x,.051,gas(r,.294,262.*s,.042,-4.,.81),-12.9)
    layer(x,j+.038,strap(r,.339,.819*s,.38,2*k+3),-8.6)
    layer(x,r.uniform(.135,.184),links(r,.896*s,.741),-14.)
    layer(x,.239,strap(r,.281,.94*s,.39,2*k+5),-15.)
    return master(key,microspace(x,r,-18.7),-14.9,-2.85,43.,14600.,.00061,.071,.58)

def vault(k):
    key='FVault'+str(k)
    r=random(key)
    x=blank(.617)
    s=.957 if k else 1.029
    layer(x,.001,strap(r,.222,.918*s,.39,5+k),-8.9)
    layer(x,.029,links(r,1.123*s,.44),-14.6)
    # The hands plant at .30 and .365 of the 0.51-0.59 second reach.
    for j in range(2):
        at=.159+.043*j
        layer(x,at,dull(r,242.*s,.011,.64),-7.-j*2.)
        layer(x,at+.005,mass(r,169.*s,.134,.96),-9.-j*1.6)
        layer(x,at-.012,strap(r,.112,1.09*s,.216,8+k+j),-9.-j*1.5)
        layer(x,at+.001,track('asphalt',ASPHALT[k+j*2],.109,s*1.25,283.,11600.),-13.-j)
        layer(x,at+.023,dust(r,.141,1.22),-14.-j)
    layer(x,.164,gas(r,.21,162.*s,.045,-3.2,.92),-13.)
    layer(x,.225,links(r,.951*s,.74),-11.2)
    layer(x,.183,strap(r,.345,.823*s,.411,3+k),-6.3)
    layer(x,.334,strap(r,.225,.963*s,.278,11+k),-11.)
    layer(x,.408,links(r,1.017*s,.49),-17.5)
    return master(key,microspace(x,r,-21.),-16.,-3.52,57.)

def ladder(k):
    key='FLadder'+str(k)
    r=random(key)
    x=blank(.341)
    # Hollow rung, forearm, then the little impulse through the upright.
    s=(1.,.959,1.067,.984)[k]
    layer(x,.0,track('steel',STEEL[k+1],.256,1.126*s,117.,13300.,.001,.086),-8.3)
    layer(x,.004,track('deck',DECK[k+1],.276,1.319*s,103.,9340.,.003,.119),-12.)
    layer(x,.009,track('stair',(3.375,4.637,5.869,7.781)[k],.254,1.146*s,183.,12700.,.005,.098),-9.8)
    layer(x,.002,plate(r,341.*s,.054,.251),-14.2)
    layer(x,.004,modes(r,.303,[(279.,-4.,.91),(633.,-1.3,.86),(1021.,-5.,.53),(1677.,-4.1,.42)],.061,.043),-15.5)
    layer(x,.007,dull(r,191.*s,.012,.37),-7.5)
    layer(x,.029,strap(r,.168,.984*s,.27,k+2),-10.4)
    layer(x,.063,links(r,1.11*s,.56),-15.8)
    layer(x,.102,strap(r,.187,1.13*s,.37,k+7),-14.)
    return master(key,microspace(x,r,-18.9),-16.6,-3.5,69.,14800.)

def leaf(k):
    key='FLeaf'+str(k)
    r=random(key)
    x=blank((.486,.422,.501,.45)[k])
    s=r.uniform(.886,1.066)
    # A branch first meets the upper arm. The leaves and stems release in
    # little groups as the pack passes. Avoid the stand bumps in the take.
    for i in range(3):
        at=(.001,.076,.174)[i]+r.uniform(.0,.034)
        length=(.173,.263,.236)[i]*r.uniform(.949,1.036)
        y=track('brush',FOLIAGE[(k*3+i)%len(FOLIAGE)],length,s*(.791,.589,.949)[i],886.,15500.,.012,.071)
        y=eq(y,(8890.,-2.7,.71),(2650.,2.3,.69))
        layer(x,at,y,(-9.,-7.8,-11.)[i])
    layer(x,.01,strap(r,.361,.958*s,.288,k+5),-9.2)
    layer(x,.023,crust(r,.322,1.327,73),-14.)
    layer(x,.055,track('grass',GRASS[k],.241,1.326*s,615.,13600.,.003,.056),-13.)
    layer(x,.188,stipple(r,.206,31,(1920.,13200.),.0024),-16.3)
    return master(key,microspace(x,r,-22.),-18.6,-4.4,151.,14900.,.0014,.062)

MOVES=((kit,4),(jump,3),(land,3),(vault,2),(ladder,4),(leaf,4))

if __name__=='__main__':
    for action,variants in MOVES:
        for i in range(variants):action(i)
