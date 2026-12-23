"""Exterior game geometry of the articulated mount and sliding barrel."""
from tank_core import *

SHIELD=paint('6a6e57',.63,.24,0,.96,'grit')
COVER=paint('54574a',.67,.17,0,.92,'grit')
INSUL=paint('888062',.68,.22,0,.89,'grit')
LINER=paint('2a2e2c',.66,.35,0,.86)
HAZE=paint('383b38',.53,.39,0,.88,'milled')

def mount(full):
    # The cheek blocks hide the yaw race. The weather boot and both sight
    # channels follow elevation, separate from the recoiling sleeve.
    sections=[]
    for x,w,h in ((-31.,39.,26.),(-16.,40.,31.),(21.,39.,30.6),(37.,35.,26.),(43.,28.,21.)):
        sections.append([(x,-w+7,-h),(x,w-7,-h),(x,w,-h+6.),(x,w,h-6.),
                         (x,w-8.,h),(x,-w+8.,h),(x,-w,h-6.),(x,-w,-h+6.)])
    skin(sections,PIV if full else SHIELD,False)
    if full:
        # Soft bellows, bolted retaining flange and abrasion strips.
        folds=[(-33.,30.),(-31.,31.3)]
        for i in range(5):folds.extend([(-30.+5.*i,31.),(-27.5+5.*i,33.4)])
        folds.append((-5.1,31.6))
        lathe(O,X,folds,PADDED,13,False)
        lathe(O,X,[(34.,26.7),(39.,27.3),(42.,27.1),(43.,24.4),(46.,23.71),(51.,23.4),(53.,20.1)],
              SHIELD,19,False)
        ring((50.42,0.,0.),X,24.3,21.7,1.81,IRON,17)
        ring((53.,0.,0.),X,20.8,16.,1.61,LINER,18)
        for i in range(10):
            a=tau*i/10.
            p=V(42.59,cos(a)*25.4,sin(a)*25.4)
            hexnut(p,X,1.57,BOLT,False)
        for s in S:
            box((.0,s*28.,28.4),(31.,7.1,5.3),SHIELD,1.14)
            handle((-13.,s*23.,30.1),(12.,s*23.,30.1),Z,4.7,1.26,BOLT,5)
            bar((-27.,s*37.,7.),(26.,s*37.,9.),5.27,8.52,RIB,1.1)
            for x in (-19.,13.):hexnut((x,s*28.,31.27),Z,1.38,BOLT,False)
        # Recessed, dark front aperture opposite the smaller barrel.
        with frame((28.,-30.,-4.)):
            box(O,(29.,13.,17.),FIELD,1.74)
            cylinder((11.,0.,0.),(19.,0.,0.),5.2,LINER,11)
            disk((19.14,.0,.0),X,4.2,CHAR,10,ref=Y)
            disk((19.22,.0,.0),X,2.4,EYE,9,ref=Y)
    else:cylinder((16.,.0,.0),(52.,.0,.0),23.6,SHIELD,10)
    with frame((0.,31.,-6.)):
        box((31.,0.,0.),(33.1,16.,17.),PIV,1.83 if full else 0.)
        if full:
            lathe(O,X,[(42.,8.7),(46.,8.71),(49.,6.7),(53.,6.5),(54.,4.7),
                       (69.,4.34),(71.,3.1),(81.,2.83),(82.,3.71),(88.,3.7)],LINER,11)
            for x in (56.,61.,68.,71.):cylinder((x,0.,0.),(x+2.7,0.,0.),4.73,HAZE,9)
            disk((88.1,.0,.0),X,2.75,BLACK*.48,9,ref=Y)
        else:cylinder((36.,.0,.0),(88.,.0,.0),4.4,LINER,7)

def sleeve(a,b,r,mat,full=True):
    front=r*.981
    lathe(O,X,[(a,r*.921),(a+1.6,r),(b-1.6,front),(b,front*.94)],mat,16 if full else 10,False)
    if full:
        for i in range(4):
            with frame(O,X,45.+90.*i):
                bar((a+1.1,r,.0),(b-1.36,front,.0),1.53,1.13,mat*.82,up=Y)
        for p in (a+2.1,b-5.3):
            cylinder((p,.0,.0),(p+3.,.0,.0),r+.71,FIELD,16,cap=False)
            with frame((p+1.5,.0,.0),X,16.):
                box((0.,0.,r+.51),(4.1,6.1,2.51),BOLT,.64)

def barrel(full):
    if not full:
        lathe(O,X,[(21.,17.),(83.,16.),(87.,13.),(219.,12.26),(237.,16.8),(302.,16.3),
                   (317.,11.72),(481.,10.4),(529.,9.2),(531.,10.6),(CANNON,10.6)],SHIELD,10,False)
        disk((CANNON-.5,.0,.0),X,9.83,CHAR*.71,10,ref=Y)
        cylinder((521.,.0,.0),(528.,.0,.0),10.47,LINER,9)
        return
    # Exposed, polished sliding section. Nothing behind the armored mantle is modeled.
    lathe(O,X,[(17.,17.33),(81.,17.2),(85.,17.1),(87.,15.67)],STEEL2*.68,20,False)
    lathe(O,X,[(82.,17.5),(84.,18.7),(90.,18.72),(93.,16.4),(108.,15.26)],COVER,19,False)
    cylinder((98.,.0,.0),(512.,.0,.0),10.26,LINER,14,9.47)
    sleeve(104.,165.,14.91,SHIELD,True)
    sleeve(167.,224.,14.41,INSUL,True)
    lathe(O,X,[(218.,13.41),(224.,13.51),(242.,17.7),(248.,17.91),
               (291.,17.54),(298.,17.4),(319.,12.21)],COVER,18,False)
    for x in (245.,288.):
        lathe(O,X,[(x,17.33),(x+.7,18.3),(x+3.46,18.3),(x+4.09,17.37)],FIELD,18,False)
    for s in S:
        bar((244.,s*17.82,.0),(290.,s*17.58,.0),1.54,1.31,SPRING,up=Y)
        # Faint factory inspection code on the sleeve.
        label((267.,s*18.15,3.8),X*17.*s,Z*6.51,'plate',MARK*.77,n=Y*s)
    sleeve(317.,398.,12.4,SHIELD,True)
    sleeve(400.,476.,11.41,COVER,True)
    lathe(O,X,[(472.,10.8),(483.,10.49),(489.,9.86),(526.,9.67),(532.,10.31),
               (541.,10.41),(CANNON,9.87),(CANNON,7.29),(CANNON-7.5,7.29)],HAZE,18,False)
    disk((CANNON-7.34,.0,.0),X,7.31,BLACK*.51,18,ref=Y)
    ring((CANNON-1.07,.0,.0),X,10.11,8.,1.36,IRON,18)
    for x in (486.,511.):cylinder((x,.0,.0),(x+2.4,.0,.0),10.49,IRON*.78,15,cap=False)
    # Exterior collar and a compact alignment marker at the muzzle.
    cylinder((496.,.0,.0),(507.,.0,.0),11.14,SPRING,17)
    box((501.,.0,12.41),(12.,11.1,8.1),SPRING,1.7)
    box((500.,.0,15.4),(9.,8.31,6.31),FIELD,1.13)
    panel((495.34,.0,15.3),Y*6.7,Z*4.6,VIEW,-X)
    for s in S:hexnut((501.,s*5.61,13.),Y*s,1.19,IRON)

def build():
    m=open_mesh('Mantlet');mount(True);finish(m,20,26.)
    m=open_mesh('Barrel');barrel(True);finish(m,22,28.)
    m=open_mesh('GunLow');mount(False);barrel(False);finish(m,12,24.)

if __name__=='__main__':build()
