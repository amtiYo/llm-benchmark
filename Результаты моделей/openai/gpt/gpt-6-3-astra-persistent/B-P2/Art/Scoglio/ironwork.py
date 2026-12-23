"""Static maritime antiquities. Salt bloom on disused bronze and steel."""
from watch import *

def gun(g):
    L=g.piece('Gun','Fittings','Steel','RoofR')
    with L.at((1904,1126,ROOF),angles=(0,0,17)):
        n=L.pick(30,14,7)
        L.collider((0,0,11),(429,429,22))
        L.collider((0,0,84),(143,143,131))
        L.collider((18,0,182),(112,264,172))
        L.collider((-119,-88,96),(92,109,98))
        L.collider((194,0,233),(333,33,42),rise=.4245)
        if L.far:
            L.pin((0,0,0),256,22,Joint,Z,9)
            L.pin((0,0,21),64,119,Bow,Z,6)
            L.box((17,0,176),(57,273,158),Kelp)
            L.beam((-151,0,122),(381,0,348),34,39,Bow)
            return
        L.lathe(O,[(0,279),(10,279),(11,257),(22,255)],Joint,n,flat=True)
        L.disc((0,0,22.4),234,'range',Z,n,up=-X)
        if L.hi:
            L.latheRing((0,0,26),253,4.1,Oxide,35)
            for i in range(24):
                a=tau*i/24
                with L.at(az(a)*266,angles=(0,0,degrees(a))):
                    L.box((0,0,11),(15,5,4),Bronze)
                    L.pin((1,0,12),2.3,4,Iron,Z,6)
        L.pin((0,0,23),135,13,Oxide,Z,n)
        L.lathe((0,0,35),[(0,112),(12,96),(22,81),(31,61),(77,46),(82,64),(93,66)],Bow,n,flat=True)
        for z,r,h,m in [(31,127,7,Marine),(58,81,6,Bronze),(104,59,9,Iron),(124,73,9,Oxide)]:
            L.pin((0,0,z),r,h,m,Z,n)
        if L.hi:
            for i in range(18):
                p=az(i*pi/9)
                L.pin(p*119+Z*38,4,4.3,Bolt,Z,7)
                if i%2==0:L.beam(p*87+Z*51,p*44+Z*105,8,11,Oxide)
        L.box((-16,0,138),(157,142,24),Bow,L.pick(5,0,0))
        for s in (-1,1):
            # Tapered cheeks flank the blind barrel and the display trunnion.
            outer=[(-95,131),(52,131),(31,201),(12,224),(-13,228),(-47,196)]
            for y in [37*s,56*s]:
                L.face([(x,y,z) for x,z in outer],Kelp,Y*s*(1 if abs(y)==56 else -1))
            for j,(x,z) in enumerate(outer):
                x1,z1=outer[(j+1)%len(outer)]
                L.face([(x,s*37,z),(x,s*56,z),(x1,s*56,z1),(x1,s*37,z1)],Bow,unit((z1-z,0,x-x1)))
            L.pin((0,s*43,192),22,25,Bow,Y*s,n)
            L.pin((0,s*65,192),15,9,Bronze,Y*s,L.pick(13,7,5))
            # The articulated shield folds back around the pedestal.
            profile=np.array([[45,102],[65,261],[44,294],[-28,300],[-79,284]])
            for j in range(len(profile)-1):
                a,b=profile[j:j+2]
                y0=31 if j<2 else 23
                y1=117 if j<2 else 128
                u=v([a[0],s*y0,a[1]]);q=v([b[0],s*y0,b[1]])
                r=q+Y*(y1-y0)*s-X*19;t=u+Y*(y1-y0)*s-X*19
                N=unit(np.cross(t-u,q-u))*s
                L.face([u,t,r,q],Oxide,N)
                L.face([u-4*N,t-4*N,r-4*N,q-4*N],Bow,-N)
                L.beam(t,r,8,6,Bow)
                L.beam(u,q,7,6,Kelp)
                if L.hi:
                    L.beam(u,t,6,6,Bow)
                    for pos in np.linspace(.08,.92,4):L.pin(blend(u,t,pos)-N,2.1,4,Helm,N,6)
            L.beam((24,117*s,101),(-82,138*s,126),9,9,Bow)
            if L.hi:
                with L.at((54,74*s,189),angles=(0,7,12*s)):
                    L.box((0,0,0),(6,68,74),Bar,2.1)
                    L.rect((3.2,0,0),65,65,'station' if s>0 else 'crest',X)
                # Turning wheel, greasy teeth and counterweight.
                L.pin((-61,s*63,162),9,31,Iron,Y*s,13)
                L.latheRing((-61,s*90,162),29,3.8,Bronze,17,Y)
                for i in range(6):
                    a=i*pi/3
                    L.rod((-61,s*90,162),(-61+28*cos(a),s*90,162+28*sin(a)),2.3,Oxide,5,False)
                L.pin((-61,s*90,190),4,15,Iron,Y*s,7)
                for j in range(11):
                    a=pi*.14+j*.19
                    L.box((-6-49*cos(a),s*62,188-49*sin(a)),(6,8,9),Oxide,angles=(0,-degrees(a),0))
                L.rod((-112,s*79,89),(-62,s*62,141),6.2,Bow,8)
                for z in [111,126,139]:
                    L.box((-115,s*85,z),(32,13,5),Kelp)
            L.rod((-135,s*61,77),(-112,s*61,135),4,Oxide,7)
        # Slatted seat with curved backrest, chipped enamel and foot rest.
        L.rod((-85,-68,112),(-155,-86,87),9,Bow,8)
        L.box((-137,-91,92),(63,63,12),Kelp,L.pick(5,0,0))
        L.box((-163,-91,117),(10,58,43),Bow,L.pick(4,0,0),angles=(0,-7,0))
        if L.hi:
            for x in range(-151,-109,12):L.box((x,-91,99),(9,52,5),plank(L),1.2)
            L.pipe([(-153,-61,93),(-124,-122,37),(-72,-122,37),(-61,-69,96)],3,Bow,7)
            L.box((-94,-121,44),(58,31,7),Iron,1.5)
            for x in range(-112,-73,8):L.box((x,-121,49),(4,21,3),Oxide)
        with L.at((0,0,192),angles=(0,-23,0)):
            L.lathe(O,[(-157,33),(-61,33),(-54,24),(35,23),(42,21),(185,17),(193,14),(339,11),(350,16),(379,16)],
                    Bow,n,axis=X,flat=True)
            L.box((-109,0,0),(97,71,79),Kelp,L.pick(7,0,0))
            L.pin((-164,0,0),33,18,Iron,X,n)
            L.pin((378,0,0),12,2.1,Obsidian,X,n)
            for x,r,l,m in [(35,27,12,Oxide),(78,23,9,Bronze),(174,19,21,Kelp),(319,16,6,Kelp),(373,18,7,Oxide)]:
                L.pin((x,0,0),r,l,m,X,L.pick(14,8,5))
            if L.hi:
                for s in (-1,1):
                    L.pin((-62,0,s*29),10,123,Oxide,X,11)
                    L.pin((49,0,s*29),12,23,Kelp,X,9)
                    L.box((-121,s*36,0),(49,4,47),Oxide,1.4)
                for i in range(8):
                    a=i*pi/4
                    L.pin((-163,26*cos(a),26*sin(a)),3.9,6.1,Bronze,-X,6)
                L.pin((-97,-35,31),7.2,48,Bow,X,11)
                L.pin((-114,-35,31),8,19,Rubber,X,10)
                L.pin((-62,-35,31),8,24,Bronze,X,8)
                L.pipe([(-114,-74,-22),(-83,-77,-18),(-45,-76,-8),(-22,-67,19),(-14,-29,32)],3.3,Coal,7)
                L.box((-138,0,42),(26,48,5),Wrought)
                L.rect((-139,0,44.7),39,19,'gear',Z,X)

def canvas(g):
    L=g.piece('Sail','Fittings','Equipment','LandingL')
    x0=-2233;y0=-1276
    with L.at((x0,y0,DECK)):
        poles=[(-274,-355,266),(-274,355,298),(251,355,278),(251,-355,292)]
        for x,y,z in poles:
            L.collider((x,y,z*.5),(12,12,z))
            L.pin((x,y,0),5.4,z+9,Bow,Z,L.pick(7,5,3))
            if L.mid:
                L.pin((x,y,z),8,11,Iron,Z,6)
                L.pin((x,y,0),13,18,Bar,Z,8)
        L.collider((0,0,271),(527,712,23))
        u,vv=np.meshgrid(np.linspace(0,1,L.pick(15,9,4)),np.linspace(0,1,L.pick(19,10,4)))
        z=266*(1-u)*(1-vv)+298*(1-u)*vv+278*u*vv+292*u*(1-vv)
        z+=24*np.sin(pi*u)-29*np.sin(pi*vv)+3.6*np.cos(31*u+2*vv)*np.sin(pi*vv)**2+2*np.sin(21*vv-u)
        x=-274+525*u+np.sin(pi*vv)*33*(1-2*u)
        y=-355+710*vv+np.sin(pi*u)*47*(1-2*vv)
        p=xyz(x,y,z)
        L.panel(p,cloth('7c836b'),Z,cloth('686f55'),shift=1.1)
        if L.mid:
            for pts in [p[0],p[-1],p[:,0],p[:,-1]]:
                L.pipe(pts,3.5,Pine,L.pick(5,3,3))
            for x,y,z in poles:
                q=v([x*.83,y*.86,23])
                L.rod((x,y,z-15),q,1.6,Hemp,4)
                L.pin(q-Z*23,5.4,28,Bronze,Z,6)
            if L.hi:
                L.pipe(p[:,p.shape[1]//2]-Z*6,4.6,Bow,7)
                for j in [3,11]:L.pipe(p[:,j]+Z*1.6,1.8,Pine,4)
                for x,y,z in poles:
                    L.rod((x,y,z-18),(0,0,274),2.2,Bow,5)
    L=g.piece('Posts','Fittings','Equipment','LandingL')
    with L.at((x0,y0,DECK)):
        # Distant watchers can read the binocular tripod against the sky.
        L.solid(-173,-94,-144,132,0,77,Kelp)
        L.solid(-96,-34,-149,-81,0,57,Bow)
        L.collider((84,132,78),(82,79,156))
        if L.mid:
            for z in [9,37,68]:L.box((-133,-6,z),(87,289,9),plank(L),L.pick(2,0,0))
            for y in range(-114,111,72):
                L.box((-133,y,94),(74,62,33),Bow,L.pick(4,0,0))
                L.rect((-95.6,y,94),50,24,'gear')
                if L.hi:
                    for side in (-1,1):L.box((-133,y+21*side,93),(77,8,39),Marine)
            L.pin((87,131,109),6.3,37,Iron,Z,9)
            for j in range(3):L.rod(v([87,131,0])+az(j*tau/3)*53,(87,131,120),4,Bow,7)
            L.box((87,131,144),(36,33,21),Kelp,2)
            for s in (-1,1):
                L.pin((102,131+s*14,145),8.7,66,Bow,-X,10)
                if L.hi:
                    L.pin((42,131+s*14,145),11,11,Bronze,-X,9)
                    L.disc((30,131+s*14,145),8,Wet,-X,9)
                    L.pin((111,131+s*14,145),5.6,24,Rubber,-X,9)
        else:
            L.pin((87,131,0),7,132,Bow,Z,4)
            L.box((87,131,145),(45,38,25),Iron)
