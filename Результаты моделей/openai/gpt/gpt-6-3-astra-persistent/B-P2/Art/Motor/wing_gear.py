"""Skua undercarriage. Trailing links, brake packs, tire grooves and doors."""
from wing_core import *

TYRE=paint('eff0e9',.79,.02,.0,.88,'tyre')
RIM=paint('e1e3e1',.47,.38,.0,.82,'rim')
SPAR=paint('c1c6c1',.52,.38,.0,.79,'grit')
RUB=paint('313331',.86,.02,.0,.91,'seal')
BRAKE0=paint('595e5d',.54,.34,.0,.84,'grit')
HOSE=paint('2e3231',.68,.04,.0,.87)
CAP=paint('a89368',.56,.37,.0,.88,'grit')

def wheel(r,w,full):
    n=28 if full else 12
    if not full:
        cylinder((0.,-w,.0),(0.,w,.0),r,RUB,n)
        for s in S:disk((0.,s*(w+.15),.0),Y*s,r*.64,RIM,n,ref=X)
        return
    profile=[]
    for f,scale in ((-1.,.62),(-1.06,.764),(-1.,.87),(-.89,.948),(-.63,.992),
                    (-.47,1.),(-.41,.957),(-.33,.957),(-.28,1.),(.0,1.),
                    (.28,1.),(.33,.957),(.41,.957),(.47,1.),(.63,.992),
                    (.89,.948),(1.,.87),(1.06,.764),(1.,.62)):
        profile.append((w*f,r*scale,SHADE if .32<abs(f)<.43 else RUB))
    lathe(O,Y,profile,RUB,n,False)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            p=Y*(1.071*w)
            disk(p,Y,r*.874,TYRE,n,ref=X)
            disk(p+Y*.23,Y,r*.642,RIM,n,ref=X)
            lathe(p,Y,[(.0,r*.555),(.91,r*.558),(1.11,r*.589),(.61,r*.626),(.0,r*.64)],
                  SPAR,n,False)
            cylinder(p,p+Y*1.82,r*.21,LIP,12,r*.167)
            disk(p+Y*1.86,Y,r*.123,MAG,10,ref=X)
            for i in range(7):
                t=i*tau/7.
                c=p+Y*.31+V(cos(t)*r*.261,.0,sin(t)*r*.261)
                cap(c,Y,.94,BRAKE0,False)
            panel(p+Y*.181+X*r*.736,.09*r*X,.115*r*Z,IVORY,Y)
IVORY=paint('c0bb9c',.66,.08,.0,.76)

def main(side,full):
    suffix='L' if side<0 else 'R'
    m=start('Gear'+suffix+('' if full else 'Low'))
    with frame(axes=(X,Y*side,Z)):
        p=MAIN_DELTA
        a=V(.0,-7.,-4.);b=V(-9.,-7.,-72.)
        cylinder(a,b,6.51,SPAR,12 if full else 6)
        cylinder(b+Z*.46,p-Y*16.,4.47,METAL,10 if full else 6)
        cylinder(p-Y*23.,p-Y*7.,5.46,SPAR,10 if full else 6)
        bar((-2.,-7.,-38.),(22.,4.,4.1),4.8,7.2,SPAR,1.1 if full else .0)
        if full:
            cylinder((-16.,.0,.0),(17.,.0,.0),7.51,LIP,12)
            for z in (-11.,-20.,-50.,-64.):
                q=mix(a,b,(z-a.z)/(b.z-a.z))
                cylinder(q+Z*2.7,q-Z*2.7,7.4,SPAR,11)
                bolt(q+X*6.92,X,1.69,BRAKE0)
            for u,v in (((-8.,-7.,-55.),(-29.,-7.,-74.)),((-29.,-7.,-74.),(-16.,-8.,-99.))):
                bar(u,v,4.51,3.8,SPAR,.67)
            cylinder((-29.,-11.,-74.),(-29.,-3.,-74.),3.93,LIP,9)
            cap((-29.,-11.,-74.),-Y,1.38,CAP)
            cylinder(p-Y*22.,p-Y*15.,13.7,BRAKE0,13)
            disk(p-Y*22.14,-Y,11.31,RIM,13,ref=X)
            pipe([(1.,-13.,3.),(1.,-14.,-16.),(-3.,-14.,-47.),(-5.,-16.,-64.),
                  (-14.,-17.,-71.),(-21.,-15.,-86.),(-20.,-16.,-99.)],1.14,HOSE,6)
            pipe([(1.,-11.,6.),(4.,-4.,-5.),(2.,-2.,-17.),(-4.,-1.,-46.),
                  (-6.,4.,-61.),(-17.,-1.,-77.)],.91,HOSE,6)
            bar((15.,-3.,4.),(-3.,-4.,-36.),4.48,3.56,METAL,.68)
            box((.0,-13.,-18.),(7.,3.8,8.7),PANEL0,.43)
            label((.0,-15.1,-18.),X*6.68,Z*4.,'tape',MARK,n=-Y)
        # One drag door per strut. At full retraction the broad panels are
        # parallel to the wing root and the tires disappear inside the bay.
        outline=[(25.,-9.),(22.,-28.),(3.,-64.),(-1.,-81.),(-35.,-79.),
                 (-41.,-36.),(-36.,-11.)]
        poly=[V(x,18.64,z) for x,z in outline]
        prism(poly,-Y*3.4,LOW)
        if full:
            for z in (-21.,-56.):
                bar((-3.,-2.,z),(-4.,18.1,z),3.7,3.7,SPAR)
            for x in (-31.,-.0,11.):
                p0=V(x,14.4,-12.)
                bar(p0,p0+V(-4.,0.,-51. if x<5 else -26.),1.84,2.1,SPAR)
            bar((-31.,15.,-47.),(8.,15.,-32.),2.47,2.61,LIP)
            for x,z in ((-31.,-13.),(-29.,-72.),(-11.,-72.),(15.,-13.)):
                cap((x,18.86,z),Y,1.13,LIP,False)
            label((-13.,18.81,-49.),X*20.,Z*10.,'tape',MARK,n=Y)
            box((-7.,19.,-23.),(49.6,1.41,2.8),LIP)
        # A low-profile inboard bracket nests against the wing spar.
        def compact(points):
            q=points.copy()
            y=points[:,1]*side
            q[:,1]=np.maximum(y,y*.46)*side
            return q
        a=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
        move(a,compact)
        m.v=[z.tobytes()for z in a];m.unique={}
        if not full:
            with frame(p):wheel(31.5,10.64,False)
    finish(m,19 if full else 9,20.,.4)

def nose(full):
    m=start('Nose'+('' if full else 'Low'))
    p=NOSE_DELTA
    n=13 if full else 6
    cylinder((0.,0.,0.),(.0,.0,-53.),6.11,SPAR,n)
    cylinder((.0,.0,-52.),(-1.,.0,-79.),4.1,METAL,n)
    cylinder(p-Y*13.,p+Y*13.,3.9,LIP,n)
    bar((-3.,-13.,-74.),(-3.,13.,-74.),4.42,5.1,SPAR,.81 if full else .0)
    for s in S:
        bar((-3.,11.1*s,-74.),p+Y*(11.46*s),4.6,5.33,SPAR,.81 if full else .0)
    if full:
        for z in (-12.,-27.,-45.,-53.):
            cylinder((.0,.0,z+.31),(.0,.0,z-2.31),6.74,SPAR,11)
            bolt((-6.37,0.,z-1.11),-X,1.17,LIP)
        cylinder((.0,-10.,.0),(.0,10.,.0),6.24,SPAR,13)
        for a,b in (((-4.,.0,-16.),(-23.,.0,-32.)),((-23.,.0,-32.),(-5.,.0,-51.))):
            bar(a,b,4.3,4.7,SPAR,.66)
        cylinder((-23.,-4.,-32.),(-23.,4.,-32.),3.71,BRAKE0,9)
        box((5.,.0,-48.),(9.23,17.1,15.2),LIP,1.56)
        lamp((10.,.0,-48.),X,6.18,BULB)
        for s in S:
            cap((-23.,4.*s,-32.),Y*s,1.91,CAP)
            cap(p+Y*s*13.72,Y*s,2.1,BRAKE0)
        pipe([(3.,-5.,-6.),(.0,-8.,-19.),(1.,-7.,-38.),(-1.,-10.,-55.),
              (-3.,-7.,-71.),(-6.,-12.,-81.),(-5.,-14.,-94.)],.86,HOSE,6)
    else:
        with frame(p):wheel(24.5,7.61,False)
    finish(m,19 if full else 8,17.,.4)

def doors(side):
    m=start('Door'+('L' if side<0 else 'R'))
    with frame(axes=(X,Y*side,Z)):
        a=[(-73.,-16.1,-2.),(-73.,-.0,-2.),(67.,.0,-2.),(73.,-7.,-2.),
           (71.,-16.1,-2.)]
        a=[(x,y,z+.077*x)for x,y,z in a]
        prism(a,Z*2.8,LOW)
        for y in (-14.,-3.):
            bar((-72.,y,.89-.077*72.),(67.,y,.89+.077*67.),1.2,1.31,SPAR)
        for x in (-57.,-13.,31.,59.):
            box((x,-8.,1.+.077*x),(3.21,12.,1.4),SPAR,.34)
            cylinder((x-4.,.0,.077*x),(x+3.9,.0,.077*x),1.38,LIP,8)
        label((24.,-8.,-.21),V(17.,.0,1.309),-Y*8.6,'tape',MARK,n=-Z,offset=.13)
    finish(m,13,9.,.29)
def build():
    for tag,r,w in (('Main',31.5,10.64),('Front',24.5,7.61)):
        m=start(tag);wheel(r,w,True);finish(m,18,14.,.28)
    for s in S:doors(s)
    for full in (True,False):
        nose(full)
        for s in S:main(s,full)
if __name__=='__main__':build()
