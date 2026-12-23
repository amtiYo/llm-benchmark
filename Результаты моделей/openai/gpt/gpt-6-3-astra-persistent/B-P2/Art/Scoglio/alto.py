"""Access, navigation beacons, rescue equipment and placement metadata."""
from duty import *

def ceilinglamp(L,p,ceiling,warm=False):
    if L.far:return
    with L.at(p):
        L.box((0,0,12),(107,27,17),Bow,L.pick(3,0,0))
        L.box((0,0,1),(94,19,7),Honey if warm else Tube)
        for x in (-37,37):
            L.pin((x,0,18),2.1,ceiling-p[2]-14,Iron,Z,5)
            if L.hi:
                L.box((x,0,2),(4,26,12),Oxide)
                L.pin((x,0,ceiling-p[2]-17),5.5,17,Iron,Z,6)
        if L.hi:
            for y in (-7,7):L.rod((-50,y,-3),(50,y,-3),1.2,Bronze,5)
            L.pipe([(38,7,21),(56,12,24),(62,8,39),(62,3,ceiling-p[2])],1.6,Cable,5)
def lifering(L,p):
    if L.far:return
    with L.at(p):
        L.box((0,0,0),(9,45,92),Bar)
        L.latheRing((21,0,0),45,10,Flare,L.pick(29,13,7),X)
        if L.hi:
            for j in range(4):
                t=pi*.25+j*pi*.5
                q=xyz(21,45*cos(t),45*sin(t))
                e=xyz(0,-sin(t),cos(t))
                L.rod(q-10*e,q+10*e,11,PaintedWhite,8)
            a=np.linspace(0,tau,49)
            r=57+4.4*np.cos(4*a)
            L.pipe(xyz(21,r*np.cos(a),r*np.sin(a)),1.8,Hemp,5,closed=True)
            L.pipe([(4,0,34),(34,0,34),(34,0,53)],4,Oxide,6)
            L.rect((10,0,-10),27,21,'station',X)
def shutter(L,p,n=X):
    if not L.mid:return
    with L.at(p,R=np.stack((n,unit(np.cross(Z,n)),Z),axis=-1)):
        L.box((6,0,0),(17,161,96),Marine)
        L.box((13,0,0),(6,151,87),Cable)
        for z in range(-34,42,12):
            L.box((21,0,z),(18,136,6),Bow,angles=(0,27,0))
        if L.hi:
            for y in (-71,0,71):L.box((23,y,0),(17,6,94),Oxide)
            for s in (-1,1):
                for z in (-36,34):L.pin((30,s*71,z),3.7,5,Bronze,X,7)
def searchlight(L,x,y,z,yaw,pitch):
    with L.at((x,y,z),angles=(0,0,yaw)):
        L.collider((0,0,94),(56,61,188))
        if L.far:
            L.pin(O,9,175,Bow,Z,4)
            L.box((0,0,179),(68,53,56),Bow)
            return
        L.pin(O,25,11,Marine,Z,9)
        L.pin((0,0,8),8,141,Bow,Z,7)
        L.pin((0,0,99),13,18,Oxide,Z,9)
        L.box((0,0,141),(23,98,12),Bar)
        for s in (-1,1):L.box((0,s*43,165),(16,11,61),Bar)
        L.pin((0,-54,189),10,108,Oxide,Y,8)
        with L.at((0,0,189),angles=(0,pitch,0)):
            L.lathe(O,[(-57,23),(-27,37),(34,37),(38,41),(46,41)],Bow,L.pick(13,7,5),axis=X,flat=True)
            L.disc((46.1,0,0),35,Wet,X,L.pick(13,7,5))
            L.pin((-61,0,0),17,9,Iron,X,11)
            if L.hi:
                L.latheRing((47,0,0),36,3.8,Oxide,16,X)
                for j in (-1,0,1):
                    L.rod((49,32,j*18),(49,-32,j*18),1.7,Bow,6)
                    L.rod((49,j*18,32),(49,j*18,-32),1.7,Bow,6)
        if L.hi:
            L.pipe([(-65,0,182),(-79,13,149),(-48,31,96),(-8,8,61),(-4,8,27)],2.3,Cable,6)
            for i in range(6):L.pin(az(i*pi/3)*19+Z*10,3.2,5,Bronze,Z,6)
def lights(g):
    # Three circuits are visually distinguished by shade colour and bulb.
    for name,p,ceil,radius,warm in [
       ('LandingR',(-2214,1239,349),497,536,True),
       ('LoggiaL',(-675,-2403,341),497,562,True),
       ('LoggiaR',(-985,2391,340),497,547,True),
       ('Drum',(1860,0,355),497,568,True),
       ('FlankL',(1421,-725,329),497,479,False),
       ('Roof',(1815,6,803),906,507,False),
       ('RoofR',(2055,1547,818),906,486,False)]:
        L=g.parts['Scoglio'+name]
        ceilinglamp(L,p,ceil,warm)
        g.light(name,v(p)-Z*48,radius,warm)
    for name,p,n,industrial in [
        ('Gatehouse2',(-2735,-386,351),-X,False),
        ('Gatehouse2',(-2735,386,351),-X,False),
        ('Water',(2820,-204,218),X,False),
        ('ShoreR2',(-121,2969,227),Y,False),
        ('East1',(858,479,217),-X,True),
        ('East3',(858,-479,217),-X,True),
        ('South2',(-947,-1819,361),Y,False),
        ('North0',(-947,1819,361),-Y,False)]:
        L=g.parts['Scoglio'+name]
        lantern(L,p,n,industrial)
    g.light('Gatehouse2',(-2810,0,333),572,True)
    g.light('Water',(2870,-140,208),326,True)
    g.light('East1',(748,477,199),386,False)
    g.light('East3',(748,-477,199),386,False)
    # The signal room circuit is cut out by the generator in the lower gallery.
    A=g.parts['ScoglioWater']
    lifering(A,(2836,211,148))
    for k in ('L','R'):
        A=g.parts['ScoglioLanding'+k]
        y=2085 if k=='R' else -2085
        searchlight(A,-2239,y,DECK,116 if y>0 else -125,16)
        A=g.parts['ScoglioBalcony'+('0' if k=='R' else '6')]
        s=1 if k=='R' else -1
        shutter(A,(1137,1700*s,DECK+203),-X)
    # Two tall marker plaques flanking the flight of arches.
    for name,y in [('Balcony2',672),('Balcony4',-672)]:
        A=g.parts['Scoglio'+name]
        if A.mid:wallboard(A,(1123,y+251,720),(88,93),'station' if y>0 else 'crest',-X,base=Oxide,margin=4,height=21)
    # Hollow service conduits along the cold side of the covered loggia.
    for name,x0,x1,y in [('LoggiaL',-1840,-338,-2570),('TerraceL',-338,1370,-2570),
                         ('LoggiaR',-1840,-338,2559),('TerraceR',-338,1370,2559)]:
        A=g.parts['Scoglio'+name]
        if A.hi:
            for k in [0,1]:
                z=419+24*k
                A.rod((x0,y,z),(x1,y,z),6.2 if k else 9.1,Iron if k else Oxide,8)
                for x in np.arange(x0+41,x1-10,357):
                    A.pin((x,y,z),10 if k else 13,12,Bronze,X,8)
                    if k:A.rod((x,y,419),(x,y,496),4,Bar,6)
            if x0<-1000:A.pipe([(x0,y,419),(x0-45,y,419),(x0-85,y,401),(x0-97,y,362),(x0-97,y,82)],9,Bow,8)
    for name,y in [('LandingL',-1265),('LandingR',1265)]:
        A=g.parts['Scoglio'+name]
        if A.mid:
            for x in (-2421,-2058):
                A.rod((x,y-501,386),(x,y+501,386),6,Iron,6)
                for yy in (y-380,y,y+380):A.pin((x,yy,384),4,96,Bar,Z,6)
        if A.hi:
            for j in range(4):
                y0=y-491+j*260
                sag(A,(-2058,y0,384),(-2058,y0+259,384),34,2.1,Cable,8)

def recommendations(g):
    g.props=[
        ('KitBags',(-1597,628,0),14),
        ('KitStack',(-1533,-463,0),12),
        ('KitDrum',(-1414,-413,0),-19),
        ('KitGen',(-1558,-1377,0),-9),
        ('KitPallet',(545,536,0),24),
        ('KitTimber',(381,526,0),-12),
        ('KitBags',(631,-773,0),-19),
        ('KitDrum',(111,-1564,0),-36),
        ('KitStack',(-1599,1465,0),8),
        ('KitCart',(-117,-847,0),44),
        ('KitStack',(2414,-596,0),-14),
        ('KitTimber',(-2260,1926,0),4),
        ('KitCot',(-1464,-2355,0),87),
        ('KitCot',(-1485,-2577,0),87),
        ('KitDesk',(536,2496,0),-121),
    ]
    g.loot=[
        (-2161,736,0),(-568,-558,0),(1889,-1246,TOWER),
        (-2156,-1765,0),(-877,2322,0),(550,-2520,0),(1781,731,0),
        (2132,-1487,0),(1220,-735,0),
        (-2223,-1492,DECK),(-2130,1734,DECK),(641,2555,DECK),
        (-908,-2270,DECK),(1844,-1585,DECK),(1569,815,DECK),
        (1944,-1341,ROOF),(2254,561,ROOF),(1462,1742,ROOF),
        (2438,69,DECK),(1610,2080,0)]
def join(g,dest,src):
    # The thin adjacent parapet sections at the same elevation share a parent.
    dest='Scoglio'+dest;src='Scoglio'+src
    D=g.parts[dest];S=g.parts.pop(src)
    assert S.material==D.material and S.section==D.section
    D.records.extend(S.records);D.faces.extend([f+D.nv for f in S.faces])
    D.nv+=S.nv;D.nt+=S.nt
    D.boxes.extend(S.boxes)
    assert len(D.boxes)<=10,(dest,src,len(D.boxes))
    swap=lambda k:dest if k==src else k
    g.links=list(dict.fromkeys([(swap(a),swap(b)) for a,b in g.links]))
    g.lights=[(swap(p),q,r,w) for p,q,r,w in g.lights]
def supports(g):
    for k in ('L','R'):
        join(g,'CapChamfer'+k+'0','CapChamfer'+k+'1')
        join(g,'CapUpper'+k,'CapGun'+k)
        if k=='L':
            join(g,'CapShoreL0','CapShoreL1')
            join(g,'CapShoreL2','CapShoreL3')
        else:
            join(g,'CapShoreR3','CapShoreR2')
            join(g,'CapShoreR0','CapShoreR1')
        g.link('Chamfer'+k+'0','Landing'+k)
        g.link('Divide'+k,'Terrace'+k)
        g.link('Pierces'+k+'1','Flank'+k)
        g.link('Capsule'+k+'1','Roof'+k)
    join(g,'CapGatehouse0','CapGatehouse1')
    join(g,'CapGatehouse3','CapGatehouse4')
    join(g,'CapSea','CapLookL')
    join(g,'CapSea','CapLookR')
    g.link('Land2','Causeway')
    g.link('South2','LoggiaL')
    g.link('North0','LoggiaR')
    g.link('East2','Drum')
    g.link('Balcony3','Roof')
    g.link('Watch3','WatchRoof')
def build(level):
    g=Outpost(level)
    terraces(g);panels(g);panels(g,True);arcade(g)
    flights(g);plots(g);doors(g)
    tower(g);aerial(g);rangefinder(g);flags(g)
    gun(g);canvas(g)
    command(g);power(g);stores(g)
    lights(g);recommendations(g);supports(g)
    return g
