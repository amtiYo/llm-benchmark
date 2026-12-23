"""Windbreak, fire-step fixtures, cistern and surviving historic pieces."""
from stores import *
from crown import Clay,Teal,Signal

def cistern(g):
    L=g.piece('Cistern','Fittings','Concrete')
    with L.at((-119,383,0),angles=(0,0,17)):
        n=L.pick(16,12,8)
        # Reused well head with a locked inspection grille on the mouth.
        for r,z,h,w,m in [(112,8,16,57,Joint),(97,46,61,29,Rock),(104,76,11,39,Cut),(107,87,17,40,Cut)]:
            if L.hi and z in (46,87):
                for i in range(12):
                    t=(i+(.5 if z==46 else 0))*pi/6
                    a=np.linspace(t+.006,t+pi/6-.006,3)
                    wedge(L,a,[(r,z-h/2),(r,z+h/2),(r-w,z+h/2),(r-w,z-h/2)],blockmat(L,.86 if z==46 else 1.),closed=True)
            else:bandring(L,r,z,h,w,m,n)
        L.disc((0,0,13),67,Tar,Z,n)
        L.collider((0,0,47),(184,184,94))
        for s in (-1,1):
            L.box((0,s*87,165),(12,11,167),Iron,L.pick(1.37,0,0))
            L.collider((0,s*87,171),(18,16,166))
            if L.hi:
                L.box((0,s*87,104),(21,19,21),Iron,1.31)
                L.beam((0,s*87,173),(0,s*22,239),6.87,8.71,Iron)
                L.box((0,s*87,193),(22,18,16),Coal,1.14)
                L.pin((0,s*87,249),7.51,7.23,Bronze,Z,6)
        L.box((0,0,245),(14,203,13),Iron,L.pick(1.07,0,0))
        L.collider((0,0,241),(17,196,17))
        if L.mid:
            L.rod((0,-112,193),(0,112,193),4.41,Coal,7)
            L.rod((0,-51,193),(0,51,193),11.2,plank(L),L.pick(13,6,3))
            L.rod((11,13,193),(11,13,16),1.71,Hemp,5,False)
            L.box((0,109,175),(7.7,7.7,41),Iron)
            L.rod((0,108,155),(0,129,155),4.31,plank(L),6)
            for x in range(-48,49,12):L.rod((x,-69,76),(x,69,76),2.14,Coal,4,False)
            if L.hi:
                for y in range(-32,33,6):L.latheRing((0,y,193),12.07,1.97,Hemp,11,axis=Y)
                for x in [-30,30]:L.rod((-70,x,74),(70,x,74),2.21,Iron,4,False)
                L.lathe((96,-76,0),[(0,13),(3,13.2),(32,16.3),(33,16.4),(33,15.2),(2,12.58)],Tin,12,caps=False)
                L.pipe([(96,-92,27),(87,-92,33),(81,-79,38),(91,-61,32),(96,-61,27)],.87,Iron,5,samples=9)
                L.disc((96,-76,7),13.11,Wet,Z,12)

def canopy(g):
    L=g.piece('Awning','Roof','Equipment','BastionL')
    with L.at((578,-1121,DECK)):
        for s in (-1,1):
            for d in (-1,1):
                p=v([s*209,d*177,0])
                h=244+11*s+5*d
                L.rod(p,p+Z*(h+9),3.7,Iron,L.pick(8,5,3))
                L.collider(p+Z*h*.5,(9.,9.,h))
                L.box(p+Z*6,(31,29,11),Coal,L.pick(1.14,0,0))
                if L.mid:
                    L.pin(p+Z*(h+5),5.41,7.,GoldPaint,Z,7)
                    L.rod(p+Z*51,p+Z*62,4.14,GoldPaint,7,False)
                    L.beam(p+Z*(h-58),p-X*s*64+Z*(h-s*3.4),4.,5.11,Iron)
        for s in (-1,1):
            L.rod((s*209,-177,239+11*s),(s*209,177,249+11*s),3.87,Deep,L.pick(7,4,3))
            L.rod((-209,s*177,233+5*s),(209,s*177,255+5*s),3.87,Deep,L.pick(7,4,3))
        u,t=np.meshgrid(np.linspace(-1,1,L.pick(17,9,4)),np.linspace(-1,1,L.pick(14,7,3)))
        slack=(1-u*u)*(1-t*t)
        p=xyz(209*u,177*t,245+11*u+5*t-24*slack+1.9*np.sin(7*t+2*u)+1.2*np.sin(13*u+5*t))
        uv=np.stack([u*.5+.5,t*.5+.5],axis=-1)
        L.panel(p,Camo,Z,Camo,uv)
        L.collider((0,0,228),(418,354,24))
        if L.mid:
            for i,path in enumerate([p[0],p[-1],p[:,0],p[:,-1]]):
                out=[-Y,Y,-X,X][i]
                n=np.linspace(0,1,len(path))
                drop=19+6*np.cos(n*16)+3.71*np.sin(n*28-i)
                low=path-Z*drop[:,None]+out*(3.+2.71*np.sin(n*21))[:,None]
                low-=Z*(i*2.7)
                L.panel([path,low],Camo,out,Camo)
                if L.hi:L.pipe(low,1.31,Deep,4,caps=False)
            for i in [3,-4]:
                L.pipe(p[i]-Z*1.7,1.67,Hemp,L.pick(6,4,3),caps=False)
        if L.hi:
            sag(L,(-209,-177,228),(209,177,260),55,1.4,Hemp)
            sag(L,(209,-177,250),(-209,177,238),49,1.4,Hemp)
            for s in (-1,1):
                for d in (-1,1):
                    h=244+11*s+5*d
                    L.rod((209*s,d*177,h-61),(209*s,d*105,h-2.*d),2.37,Iron,6,False)
                    L.rod((209*s,d*177,h-65),(209*s,d*177,h-54),4.4,Pewter,7,False)

    # Receiver cases and bench under the shade.
    L=g.piece('HarborRadio','Fittings','Equipment','BastionL')
    desk(L,(699,-1117,DECK),180,True,False)
    hardcase(L,(505,-1232,DECK),-94,Green,'serial')
    hardcase(L,(509,-1234,DECK+46),-86,Deep,'kit')
    if L.hi:
        # Two separate tails meet at a floor gland, so casualties of a blast
        # can disappear without leaving a cable in mid air.
        with L.at((742,-1026,DECK)):
            L.box((0,0,6),(26.,19.,11.),Coal,1.1)
            L.pin((0,0,10),4.47,6.1,Pewter,Z,7)
            L.pipe([(0,0,14.),(5,-11,28),(-5,-27,62),(4,-37,91),(1,-38,102),(-17,-38,99)],1.86,Cable,6,samples=14)
    L=g.piece('Power','Fittings','Steel','GateDeck')
    with L.at((622,-594,DECK),angles=(0,0,180)):
        L.box((0,0,9),(93,161,18),Coal,L.pick(2.2,0,0))
        L.box((0,0,63),(81,146,101),Deep,L.pick(2.4,0,0))
        L.box((0,0,118),(87,153,13),Sage,L.pick(1.84,0,0))
        L.collider((0,0,62),(93,161,124))
        if L.mid:
            L.rect((40.87,-28,67),66,69,'fan',X)
            L.box((41.7,37,69),(5,47,63),Ink,L.pick(1.17,0,0))
            L.rect((44.37,37,83),41.,22.,'switch',X)
            L.rect((44.37,37,55),38.,19.,'sign',X)
            for s in (-1,1):
                L.rect((0,73.43*s,67),64,63,'grate',Y*s)
                L.box((11,48*s,127),(26.,8.,8.),Coal)
            L.rod((-22,31,122),(-22,31,156),5.87,Tar,L.pick(8,5,3))
            if L.hi:
                for i in range(6):
                    for s in (-1,1):L.box((0,74.9*s,40+i*10),(65,4.1,3.8),Steel)
                L.rod((-22,31,155),(-36,31,162),6.04,Tar,7)
                L.pin((19,-16,125),8.43,4.4,Pewter,Z,9)
                L.pipe([(39.7,46,34),(68,47,17),(91,76,4),(86,142,4),(48,180,4),(59,262,4),
                        (11,309,4),(-67,385,4),(-87,408,4),(-120,429,4.7)],2.21,Cable,6,samples=29)
                for z in [4.1,6.7,9.3]:
                    a=np.linspace(0,tau,22,endpoint=False)
                    L.pipe(xyz(58+31*np.cos(a),99+34*np.sin(a),z),1.74,Cable,5,closed=True)
    L=g.piece('Ballast','Fittings','Equipment','BastionR')
    with L.at((703,975,DECK),angles=(0,0,-13)):
        pallet(L)
        L.hit(-61,61,-54,54,0,14.8)
        hardcase(L,(25,0,14),0,Green,'box')
        hardcase(L,(-29,0,14),0,Sage,'serial')

def relic(g):
    # Decommissioned bronze field piece on its surviving oak carriage.
    L=g.piece('Gun','Fittings','Steel','SideWalkR')
    with L.at((274,1284,DECK),angles=(0,0,73)):
        L.collider((0,0,48),(164,114,96))
        L.collider((24,0,111),(229,43,43))
        for s in (-1,1):
            for x in (-51,53):
                L.rod((x,33*s,24),(x,57*s,24),23.7,plank(L),L.pick(11,7,5))
                if L.mid:
                    L.rod((x,39*s,24),(x,59*s,24),24.8,Iron,L.pick(11,7,5),False)
                    L.pin((x,57*s,24),8.74,7.4,Oxide,Y*s,7)
            L.box((0,29*s,41),(176,17,26),plank(L),L.pick(1.84,0,0))
            L.box((9,29*s,65),(133,17,22),plank(L),L.pick(1.64,0,0))
            L.box((24,29*s,83),(78,17,18),plank(L),L.pick(1.47,0,0))
            if L.hi:
                for x in [-36,42]:
                    L.box((x,39*s,49),(9.4,3.71,53),Iron)
                    for z in [35,52,68]:L.pin((x,41*s,z),2.1,2.67,Pewter,Y*s,5)
                L.latheRing((-73,40*s,37),9.46,1.41,Iron,12,axis=X)
        if L.mid:
            for x in [-51,53]:L.rod((x,-45,24),(x,45,24),7.3,Timber,7,False)
            L.box((-76,0,42),(19,51,16),Timber)
            L.rod((8,-44,93),(8,44,93),8.63,Oxide,L.pick(9,6,4))
        with L.at((9,0,104),angles=(0,-6,0)):
            profile=[(-96,4),(-93,8),(-84,8),(-79,5),(-74,13),(-68,21),(-44,22),
                     (11,19),(45,16),(111,14),(121,17),(128,17),(129,14),(129,10),(102,10)]
            if L.far:profile=[(-92,7),(-65,23),(113,14),(127,17),(128,9),(107,9)]
            L.lathe(O,profile,fade(Oxide,.77),L.pick(16,9,6),axis=X,caps=False)
            L.disc((103,0,0),10.4,Coal,X,L.pick(16,9,6))
            if L.mid:
                for x,r in [(-65,23.1),(-51,24.3),(-17,22.7),(27,19.1),(96,15.8),(116,17.1)]:
                    L.rod((x-2,0,0),(x+2,0,0),r,Oxide,L.pick(14,7,5),False)
                L.pin((-27,0,20),9.87,2.1,Bronze,Z,8)

def lamps(g):
    fixtures=[
        ('RearWalkL',(-493,-1179,306),511,False),
        ('SideWalkL',(228,-1170,306),532,True),
        ('RearWalkR',(-467,1178,306),541,True),
        ('SideWalkR',(241,1176,306),531,True),
        ('GateDeck',(579,321,304),491,False),
        ('PostDeck',(-772,-264,304),449,True),
        ('ObserverRoof',(-689,1094,650),328,False)]
    for name,p,r,warm in fixtures:
        L=g.parts['Fort'+name]
        g.light(name,p,r,warm)
        roof=name=='ObserverRoof'
        with L.at(p,angles=(0,0,90 if name in ('GateDeck','PostDeck') else 0)):
            material=Honey if warm else Tube
            L.box((0,0,15),(91,21,5),Iron,L.pick(1.3,0,0))
            L.box((0,0,10),(81,16,7),material,L.pick(2.1,0,0))
            if L.mid:
                for s in (-1,1):
                    L.rod((34*s,0,16),(34*s,0,138 if roof else 81),1.21,Cable,4,False)
                    L.box((43*s,0,11),(4.31,19,9),Slate)
            if L.hi:
                for x in [-30,-10,10,30]:
                    L.pipe([(x,-9,12),(x,-9,5),(x,9,5),(x,9,12)],.53,Coal,4,caps=False)
                sag(L,(39,0,17),(67,38,103 if roof else 80),54,1.17,Cable)
                L.rod((-119,0,112 if roof else 78),(137,0,112 if roof else 78),1.74,Cable,5,False)
    for s in (-1,1):
        L=g.parts['FortGate']
        with L.at((840,245*s,211)):
            L.box((-12,0,22),(14,18,46),Iron,L.pick(1.21,0,0))
            L.box((11,0,41),(47,7,7),Coal)
            L.rod((33,0,2),(33,0,42),2.1,Iron,5)
            L.rod((33,0,-21),(33,0,13),10.7,Honey,L.pick(8,5,4))
            if L.mid:
                L.lathe((33,0,0),[(10,11),(12,15),(22,4)],Coal,L.pick(8,5,4))
                L.rod((33,0,-25),(33,0,-19),12.4,Coal,L.pick(8,5,4))
                for i in range(4):
                    q=az(.53+i*pi/2)*10.89+X*33
                    L.rod(q-Z*21,q+Z*13,1.1,Coal,4,False)

def geranium(g):
    # One surviving pot on the old keeper's landing.
    L=g.parts['FortObserverDoor']
    with L.at((-334,1246,DECK)):
        L.collider((0,0,19),(45,45,38))
        red=paint('b64d40',.68,.04,.62,'concrete')
        leaf=paint('6a7c43',.84,.01,.58,'cloth')
        lignin=paint('4a5b32',.81,.01,.58)
        n=L.pick(15,9,5)
        outline=[(0,14.),(5,15.),(31,21.),(32,23.),(39,23.2),(40,22.),(40,19.5),(35,18.3)]
        if not L.hi:outline=[(0,14.),(35,21.),(39.,23.),(39,19.5),(35,18.)]
        L.lathe(O,outline,Clay,n,caps=False)
        L.disc(Z*35.,18.87,paint('503c2f',.89,.01,.76),Z,n)
        if not L.mid:
            L.oval(Z*49.,(23,23,14),leaf,n=5,k=3)
            return
        if L.hi:
            L.latheRing(Z*23.,19.46,1.13,fade(Clay,.83),15)
            L.latheRing(Z*27.,20.35,1.13,fade(Clay,1.16),15)
        for i in range(L.pick(14,8,4)):
            a=i*2.39996
            u=az(a)
            p=Z*34+u*5.
            b=u*L.r.uniform(5,17)+Z*L.r.uniform(46.,61.)
            L.rod(p,b,.57,lignin,3,False)
            for h in range(L.pick(4,2,1)):
                q=blend(p,b,(h+1)/(L.pick(4,2,1)))
                d=az(a+h*2.4)*L.r.uniform(8.7,16.3)
                u=d-Z*(h*1.67-5.31)
                w=np.cross(Z,d)*.38
                normal=unit(np.cross(u,w))
                tip=q+u
                mid=q+u*.58+normal*1.1
                style=fade(leaf,L.r.uniform(.61,1.17))
                for s in [-1,1]:
                    blade=[q,mid+w*s-normal*2.,tip,mid]
                    L.face(blade,style,unit(normal+s*unit(w)*.37))
                    if L.hi:L.face(v(blade)-Z*.08,style,-normal,shade=.76)
            if i%2==1:continue
            end=b+Z*L.r.uniform(9.,19.)+u*.13
            L.rod(b,end,.41,lignin,3,False)
            for j in range(L.pick(9,3,1)):
                p=end+az(j*2.4)*sqrt(j)*1.84+Z*(3.46-j*.41)
                n=unit(p-end+Z*1.47)
                c=fade(red,L.r.uniform(.81,1.24))
                L.disc(p,2.77,c,n,5)
                L.disc(p-n*.13,2.76,c,-n,5)

def dress(g):
    supplies(g)
    cistern(g)
    canopy(g)
    relic(g)
    lamps(g)
    geranium(g)
