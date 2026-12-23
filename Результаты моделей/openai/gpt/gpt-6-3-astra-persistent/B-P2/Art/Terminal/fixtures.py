"""Public lights, power cabinet, station clocks and rooftop extraction equipment."""
from arches import *
def fixtures(g):
    # Flush amber strips in anodized steel. Keep fixtures attached to the
    # specific slab above them, even on a partly destroyed building.
    for name,p,r,angle,warm in [
        ('Lounge',(-64.,-433.,368.),603,0,False),
        ('Coffee',(490.,-359.,368.),581,90,True),
        ('Coffee',(518.,481.,368.),627,90,True),
        ('Lounge',(-139.,1256.,368.),526,0,True),
        ('Coffee',(459.,1283.,368.),548,0,True),
        ('WalkSouth',(1246.,-328.,338.),581,0,False),
        ('WalkNorth',(1161.,838.,339.),582,0,True)]:
        L=g.get(name)
        with L.at(p,angles=(0,0,angle)):
            tint=CANDLE if warm else GLOW
            if L.mid:
                L.box((0.,0.,1.4),(243.,29.,17.),MILK,L.pick(1.37,0,0))
                L.box((0.,0.,-7.),(229.,27.,6.),LEAD)
                L.box((0.,0.,-10.41),(214.,17.,4.7),tint,L.pick(.94,0,0))
                if L.hi:
                    for x in bay(-106.,106.,9):L.box((x,0.,-12.31),(1.3,18.,2.8),ALLOY)
                if name.startswith('Walk'):
                    for s in (-1,1):L.rod((99.*s,0.,6.),(99.*s,0.,33.),2.1,MID,5)
            else:L.box(O,(233.,21.,11.),tint)
        g.light(name,v(p)-Z*57.,r,warm)
    # Downlights wash the mural and add a warm rim to the tiled band.
    L=g.get('Mosaic')
    if L.mid:
        for x in np.linspace(-363.,699.,7):
            L.rod((x,1469.,371.),(x,1469.,352.),2.41,LEAD,5)
            L.rod((x,1469.,358.),(x,1481.,340.),10.41,MID,L.pick(8,5,3))
            L.rod((x,1481.,340.),(x,1482.,338.),9.11,CANDLE,L.pick(8,5,3))
        L.rod((-401.,1469.,364.),(737.,1469.,364.),3.71,LEAD,5)
    L=g.get('RibAtrium')
    # A cascade of opal pendants lights the two-storey space to the left of the stairs.
    if L.mid:
        for j in range(5):
            x=-912.+sin(j*3.71)*151.;y=-317.+cos(j*3.71)*123.
            z=height(x,y,*WINGS[1])
            z0=548.+j*48.
            L.rod((x,y,z0),(x,y,z+1.),1.17,LEAD,4,False)
            L.rod((x,y,z0-9.),(x,y,z0+24.),7.11,COPPER,7)
            L.lathe((x,y,z0),[(-13.,36.),(-4.,31.),(3.,16.),(8.,6.)],NAVY,L.pick(13,7,5),caps=False)
            L.disc((x,y,z0-11.),32.,GLOW,-Z,L.pick(11,7,5))
            if L.hi:L.oval((x,y,z0-11.),(22.,22.,11.),CANDLE,n=9,k=6)
    g.light('RibAtrium',(-882.,-308.,431.),696,True)
    g.light('Drive',(-821.,LANE,431.),688,False)
    g.light('Arcade',(-711.,1723.,283.),518,True)
    # Shallow intake grilles and three marked security cameras.
    for name,points in [
            ('Coffee',[(742.,248.),(742.,-679.)]),
            ('Lounge',[(33.,938.),(-342.,-637.)]),
            ('Bridge',[(-932.,1399.)])]:
        L=g.get(name)
        if L.mid:
            for x,y in points:
                L.box((x,y,373.),(126.,64.,11.),STEEL,L.pick(1.14,0,0))
                L.skin((x,y,366.97),116.,56.,'grate',-Z,Y)
                if L.hi:
                    for i in [-32.,0.,32.]:
                        L.box((x+i,y,366.31),(2.3,60.,3.41),ALLOY)
    for name,p,yaw in [('Main',(-1531.,132.,251.),212.),('GateB',(934.,1091.,288.),-17.),('Arcade',(-1498.,1726.,299.),61.)]:
        L=g.get(name)
        if L.mid:
            with L.at(p,angles=(0,0,yaw)):
                L.rod(O,Z*51.,2.37,MID,6)
                if name=='Main':
                    L.rod(Z*51.,Z*51.-X*93.,3.67,MID,6)
                L.box(O,(38.,19.,18.7),MILK,L.pick(1.61,0,0),angles=(0,11,0))
                L.pin((18.,0.,-4.),7.41,7.11,LEAD,X,8)
                L.pin((25.31,0.,-4.),5.31,1.24,DARKGLASS,X,8)
                if L.hi:
                    L.pin((20.,-7.,-4.),.64,1.41,WARN,X,6)
                    L.box((4.,0.,11.),(49.,22.,3.7),MILK,1.13,angles=(0,9.,0))

def extract(L,p):
    with L.at(p):
        L.collider((0.,0.,66.),(293.,156.,151.))
        L.box((0,0,9.),(313.,171.,43.),LEAD,L.pick(2.31,0,0))
        L.box((0.,0.,81.),(294.,151.,111.),MILK,L.pick(4.1,0,0))
        L.box((0.,0.,142.),(308.,158.,14.),STEEL,L.pick(2.31,0,0))
        if L.mid:
            for s in (-1,1):
                L.skin((0.,s*76.,78.),253.,79.,'grate',Y*s)
                L.skin((s*147.4,0.,78.),116.,73.,'grate',X*s)
                for x in [-87.,0.,87.]:
                    L.box((x,s*81.,84.),(9.71,9.11,111.),MILK)
                if L.hi:
                    for z in range(51,121,16):
                        L.box((0.,s*77.,z),(252.,9.,4.1),STEEL,angles=(s*24.,0,0))
            for x in [-74.,74.]:
                L.rod((x,0,148.),(x,0,151.),61.,LEAD,L.pick(14,8,4))
                L.pin((x,0,151.),11.,7.,STEEL,Z,9)
                if L.hi:
                    for k in range(6):
                        ss=az(k*tau/6.)
                        dd=np.cross(Z,ss)
                        p=v((x,0.,154.))
                        L.face([p+ss*10.,p+ss*48.+dd*11.,p+ss*49.-dd*11.,p+ss*13.-dd*11.],MID,Z)
                    for r in [16.,27.,38.,49.,59.]:L.latheRing((x,0.,159.),r,1.07,ALLOY,13)
                    for j in range(3):
                        q=az(j*pi/3)*61.;p=v((x,0.,160.))
                        L.rod(p-q,p+q,1.17,MID,4,False)

def equipment(g):
    L=g.piece('Power','Fittings','Steel')
    with L.at((492.,1584.,0.),angles=(0,0,90)):
        L.collider(Z*81.,(48.,144.,162.))
        L.box(Z*84,(48.,141.,164.),STEEL,L.pick(2.7,0,0))
        L.box(Z*166.,(54.,149.,8.41),MILK,L.pick(1.14,0,0))
        if L.mid:
            for s in (-1,1):
                L.box((26.,33.*s,87.),(7.,64.,148.),MILK,L.pick(.84,0,0))
                L.skin((29.7,33.*s,41.),54.,31.,'grate')
                L.box((31.,12.*s,97.),(4.71,4.4,24.),LEAD)
            L.skin((30.,35.,132.),23.,23.,'qr')
            if L.hi:
                for y in (-37.,-51.):L.pin((30.,y,132.),3.13,.91,LED if y<-45 else WARN,X,7)
                L.pipe([(0.,-61.,161.),(0.,-63.,211.),(-21.,-71.,219.),(-39.,-82.,221.),(-39.,-88.,311.)],3.7,MID,6)
    for name,x,y,i in [('VentS',-764.,-757.,0),('VentN',216.,1417.,2)]:
        L=g.piece(name,'Fittings','Steel','RoofSouth' if i==0 else 'RoofNorth')
        z=height(x,y,*WINGS[i])+54.
        extract(L,(x,y,z))
        if L.mid:
            for s in (-1,1):
                x0=x+s*301.
                L.box((x+s*221.,y,z+49.),(172.,76.,56.),STEEL,L.pick(3.41,0,0))
                L.box((x0,y,z+37.),(66.,76.,86.),MILK,L.pick(3.41,0,0))
                L.box((x0,y,z+75.),(76.,81.,9.),LEAD)
                L.box((x0,y,z+5.),(79.,84.,19.),LEAD)
                if L.hi:
                    for j in [151.,197.,244.]:
                        L.box((x+s*j,y,z+50.),(5.41,84.,61.41),LEAD)
                    L.skin((x0+s*33.2,y,z+44.),61.,43.,'grate',X*s)
def finish(g):
    fixtures(g)
    equipment(g)
