"""ARBO local delivery van and a three-axle airport rescue tender."""
from coachwork import *

def panelvan(L):
    L.radius=20;L.strength=.32
    shell=AutoWhite
    # Lower curved wings and a sloping hood close over the axle lines.
    def top(x):return np.interp(x,[-251,179,204,236,248,251],[122,122,116.3,103.7,99.5,94.84])
    def wide(x):return np.interp(x,[-251,179,214,234,244,251],[97.71,97.71,96.64,93.31,87.31,78.51])
    path=[-251,-239,-119,-61,-6,51,86,117,179,207,234,244,251]
    axles=[-164.63,164.31]
    lowerHull(L,path,axles,35.81,24.31,40.31,98,68,shell,Iron,top,wide,179)
    for x in axles:
        for s in [-1,1]:wheel(L,(x,s*81.71,35.79),35.76,23.91,s,Zinc,False)
        if L.mid:L.rod((x,-69,35.81),(x,69,35.81),8.43,Iron,7)
    # The upper sheet is ruled along the straight cargo compartment.
    rows=v([(122,-251,179,97.71),(184,-251,129.03,94.42),(208,-250.3,109.67,93.15),
         (229,-248.7,95.41,91.61),(241.41,-244.31,85.84,89.31),
         (247.31,-237.61,73.81,83.61),(250.61,-228.41,53.79,73.21)])
    z,rear,front,width=rows.T
    sides=pts(np.c_[rear,front],width[:,None],z[:,None])
    uv=np.stack([.5+(sides[...,0]+30)/443,1-(sides[...,2]-122)/129],-1)
    for s in [-1,1]:
        L.grid(sides*v((1,s,1)),shell,uv=uv,flip=s>0)
    # Rear and roof. The last rolled edge has a riveted gutter on each side.
    L.grid([pts(rear,-width,z),pts(rear,width,z)],shell)
    L.rect((-87.31,0,250.61),282.33,146.47,shell,Z,-Y)
    screen(L,(179,0,122),(109.67,0,208),97.71,93.15,5.46)
    b=np.linspace(-1,1,L.pick(11,7,4))[None,:]
    upper=pts(front[2:,None]+(1-b*b)*np.linspace(5.46,0,len(z)-2)[:,None],width[2:,None]*b,z[2:,None])
    L.grid(upper,shell)
    # Front and rear black bumpers with fog inserts, grille and lights.
    L.box((249.61,0,41.41),(12.41,166.21,34.41),Gasket,L.pick(4.21,0,0))
    L.box((-249.71,0,34.81),(12.61,196.27,23.91),Gasket,L.pick(3.21,0,0))
    L.box((251.71,0,78.41),(4.14,84.31,35.41),Iron,L.pick(1.34,0,0))
    L.rect((253.98,0,78.46),79.71,31.11,'grille')
    L.rect((256.03,0,39.14),93.11,18.31,'grill')
    for s in (-1,1):
        L.box((254.86*s,0,56.31),(3.61,53,13.21),Gasket,L.pick(.44,0,0))
        L.rect((256.76*s,0,56.31),51.71,12.68,'license',s*X)
        L.box((251.36,59.84*s,79.31),(5.14,33.76,24.61),Gasket,L.pick(1.61,0,0))
        L.rect((254.19,59.84*s,79.31),30.76,21.14,Head,X)
        L.box((-251.21,88.36*s,113.74),(6.71,12.31,73.11),Seal,L.pick(1.42,0,0))
        L.rect((-254.73,88.31*s,113.81),10.76,69.34,Red,-X)
        if L.mid:
            for h0,lens in [(139.71,Amb),(120.11,Glass),(97.81,Tail)]:
                L.rect((-254.88,88.31*s,h0),10.42,14.61,lens,-X)
        if L.mid:
            L.box((253.16,63.41*s,40.76),(7.41,18.73,12.21),Iron,L.pick(1.14,0,0))
            L.disc((257.11,63.41*s,40.76),4.97,Glass,X,9)
            # Wrapped sections at the bumper ends.
            x0=v([206,214,234,244,251])
            q=pts(x0,s*(wide(x0)+1.71),36.31)
            L.strip(q,24.31,Gasket,Z,flip=s>0,back=True)
            L.grid([q+Z*12.13,q+Z*12.13-s*Y*3.13],Gasket,flip=s>0)
            L.box((-229.13,s*96.13,35.11),(44.46,5.61,22.17),Gasket)
            L.box((-2.31,s*98.31,53.61),(242.51,3.71,11.67),Gasket,L.pick(.61,0,0))
            L.box((-1.71,s*97.41,28.61),(239.61,5.41,8.67),Iron)
            L.box((-85.61,s*79.36,249.36),(292.61,4.87,4.63),Galv,L.pick(.94,0,0))
    def pane(x,z,s,offset=.36):
        y=np.interp(z,rows[:,0],rows[:,3])
        return v((x,s*(y+offset),z))
    # Cabin door windows, blackout seals and vertical passenger side frames.
    for s in [-1,1]:
        points=[pane(x,h,s,.67) for x,h in [(40,124),(158,124),(163,128),(107,198),(98,201),(41,201)]]
        pane_uv=[(.98,.96),(.02,.96),(0,.91),(.42,.06),(.47,.02),(.98,.02)]
        n=unit(Y*s+.053*Z)
        L.face(points,CabGlass,n,pane_uv)
        if L.mid:
            L.pipe(points,2.77,Gasket,L.pick(6,4,3),closed=True)
            L.pipe([pane(178.81,122,s),pane(109.67,208,s)],3.91,shell,L.pick(8,5,4))
            L.rod(pane(124,125,s,.91),pane(116.68,184,s,.91),1.61,Iron,L.pick(6,4,3))
            L.pipe([pane(31,124,s),pane(31,211,s),pane(101,211,s),pane(166,129,s)],.68,Iron,4,caps=False)
            sidemirror(L,pane(138,119,s,.12),s,.92)
        # Recessed load bay panel and the shop's fleet sign.
        border=[(-229,137),(-223,131),(9,131),(19,141),(19,195),(11,208),(-219,208),(-229,199)]
        outline=[pane(x,h,s,.41) for x,h in border]
        L.face(outline,fade(shell,.94),n)
        L.rect(pane(-107,168,s,.67),193.47,48.81,'van',n)
        if L.mid:
            L.pipe(outline,.97,fade(Galv,.91),L.pick(5,3,3),closed=True)
            L.pipe([pane(-236,124,s),pane(-236,218,s),pane(26,218,s),pane(26,123,s)],.66,fade(Pewter,.79),4,caps=False)
            L.pipe([pane(31,126,s),pane(31,36,s),pane(114,36,s),pane(125,69,s),pane(141,88,s),pane(166,96,s),pane(166,122,s)],.63,Gasket,4,caps=False)
            L.box((53,s*98.41,110.81),(19.21,4.91,4.11),Iron,L.pick(.87,0,0))
            if s==1:
                L.box((-118,s*98.44,109.31),(220.41,2.46,4.81),Iron,L.pick(.42,0,0))
                L.box((-1.61,s*98.31,107.81),(17.31,4.21,4.41),Gasket,L.pick(.67,0,0))
                L.pipe([pane(-123,215,s,.63),pane(-123,122,s,.63),pane(-123,42,s,.71)],.59,Iron,5,caps=False)
            if L.hi:
                L.rect((88.61,s*98.41,86.61),53.61,13.61,'van',Y*s)
                L.disc((217.61,s*96.94,71.23),6.64,Gasket,s*Y,8,ry=3.33)
                L.disc((217.61,s*97.11,71.23),5.41,Amb,s*Y,8,ry=2.61)
                L.box((-228.71,s*88.77,237.81),(11.64,3.33,6.11),Red,.61)
                for x0 in (-22.41,-98.46):L.disc((x0,s*100.27,53.61),1.81,Amb,s*Y,7)
                L.rod((-76.31,s*54.61,251.51),(41,s*54.61,251.51),1.27,Steel,5)
    if L.mid:
        # Split cargo access, butt hinges and rear step.
        L.pipe([(-251.36,0,45),(-251.37,0,150),(-250.87,0,208),(-248.91,0,229)],.77,Iron,5,caps=False)
        for s in [-1,1]:
            L.box((-251,41.46*s,161),(2.41,76.81,93.81),fade(shell,.94),L.pick(1.01,0,0))
            if s==1:L.rect((-252.46,41.46*s,166.11),67.71,19.41,'van',-X)
            else:
                L.rect((-252.44,62.96*s,131.71),14.11,14.11,'tag',-X)
            for h in [61.31,192]:
                L.box((-252.61,82.64*s,h),(5.61,13.41,6.74),Pewter,L.pick(.71,0,0))
        L.box((-253.61,-23.46,103.11),(4.11,16.71,4.71),Gasket,L.pick(.57,0,0))
        L.box((-249.31,0,235.31),(4.21,57.11,5.94),Red,L.pick(.67,0,0))

def nozzle(L):
    # Roof-mounted foam monitor with its swivel joint and hose loop.
    L.pin((284,0,304),29,19.73,Iron,Z,L.pick(12,7,5))
    L.pin((284,0,321),19.71,28.71,AutoRed,Z,L.pick(10,6,4))
    L.pipe([(284,0,337),(284,0,362),(296,0,371),(322,0,371)],10.41,AutoRed,L.pick(10,7,4))
    L.rod((322,0,371),(406,0,363.41),9.44,Zinc,L.pick(10,6,4))
    L.rod((389,0,365),(422,0,362.41),12.71,Gasket,L.pick(11,7,5))
    L.disc((422.41,0,362.41),8.11,Obsidian,X,9)
    if L.mid:
        hinge(L,(305,0,370),49,16.14,Red)
        for s in [-1,1]:
            L.beam((299,s*17,342),(308,s*17,371),8.31,16.11,AutoRed,normal=Y)
            L.pipe([(214,s*26,314),(225,s*27,353),(244,s*29,369),(266,s*24,367),(291,s*17,350)],6.41,Gasket,L.pick(8,5,4),samples=L.pick(11,6,5))
        L.pin((354,0,359),4.11,13.61,Steel,-Z,7)

def pump(L,p):
    # Recessed side pump controls, gauges and capped hose couplings.
    with L.at(p):
        L.box((0,0,0),(156.41,10.41,121.31),Gasket,L.pick(2.31,0,0))
        L.rect((0,5.41,0),147,113,Iron,Y)
        L.rect((32,5.79,12),59,62,'controls',Y)
        L.rect((27,5.86,-33),49,21,'warning',Y)
        for i in range(2):
            for j in range(2):
                x=-23.41-33.41*i;z=10-33.41*j
                L.pin((x,5.77,z),13.11,6.31,Zinc,Y,L.pick(10,6,4))
                L.pin((x,11.41,z),10.71,4.71,Red if j==0 else Gasket,Y,L.pick(9,6,4))
                if L.hi:
                    L.box((x,15.91,z),(22.41,4.11,4.81),Galv,.76)
                    L.pin((x,8.41,z+12),2.71,4.86,Iron,Z,7)
        if L.hi:
            for j in range(3):
                x=-54+23*j
                L.pin((x,5.51,37.31),9.11,3.76,Gasket,Y,9)
                L.disc((x,9.41,37.31),7.51,Cream,Y,9)
                L.rod((x,9.64,37.31),(x+3.41-j*3.1,9.64,42.11),.61,Iron,4)
            L.pipe([(-74.31,4.14,-47),(-74.31,14,-53),(74.31,14,-53),(74.31,4.14,-47)],2.3,Zinc,6)

def rescue(L):
    L.radius=39;L.strength=.34
    m=AutoRed
    def top(x):return np.full_like(x,164.61)
    def wide(x):return np.interp(x,[-550,-529,508,532,549],[136.41,148.01,148.01,143.71,132.13])
    axles=[-393,-185,318]
    path=[-550,-529,-501,-271,-41,101,197,412,489,508,532,549]
    lowerHull(L,path,axles,65.11,49.81,74.62,149,91,m,Seal,top,wide)
    for i,x in enumerate(axles):
        for s in [-1,1]:
            wheel(L,(x,119.71*s,65.11),65.08,47.41,s,Steel,True,False)
            if L.mid:
                L.box((x-77.11,s*121,52.61),(6.36,54.64,41.21),Gasket)
                L.box((x,s*148,150.46),(108.11,3.11,12.61),Lime)
        L.rod((x,-113,65.11),(x,113,65.11),16.31,Reinforced,L.pick(9,6,5))
    L.box((-158,0,231.31),(782,296,141.31),m,L.pick(5.41,2.31,0))
    L.box((-157,0,296.43),(788,292,22.31),AutoRed,L.pick(4.17,0,0),top=DeckSteel)
    L.box((-161,0,162.17),(788,298,13.71),WhiteHigh)
    for s in [-1,1]:
        L.box((-161,s*148.71,290.41),(783.17,3.74,11.47),Lime)
        L.box((-22.71,s*148.11,104.81),(161.71,4.31,99.11),Iron,L.pick(1.47,0,0))
        L.rect((-22.71,s*150.51,108.71),145,74,'grate',s*Y)
        L.box((143.71,s*147.61,101.16),(144.61,5.04,103.51),m,L.pick(1.29,0,0))
        L.rect((143.71,s*150.31,87.11),121,8.31,Lime,s*Y)
        if L.mid:
            L.box((144.67,s*150.11,126.41),(42.31,2.41,12.41),Iron,L.pick(.67,0,0))
            L.box((144.67,s*151.71,126.41),(33.71,3.11,5.21),Zinc,L.pick(.47,0,0))
            for k in range(8):
                L.box((-22.71,s*151.31,77.31+8.64*k),(148,2.31,4.14),Pewter)
        # Full-height slatted shutters and a pump bay on the right.
        for j,(x,w) in enumerate([(-421,223),(-204,179),(4,207),(170,105)]):
            if s==1 and j==1 and L.mid:
                pump(L,(x,s*146.84,226.41))
                continue
            L.box((x,s*148.21,226.43),(w,5.81,114.41),Gasket,L.pick(1.54,0,0))
            L.rect((x,s*151.36,226.46),w-6,106.31,Steel,s*Y)
            if L.mid:
                for k in range(L.pick(14,7,4)):
                    z0=176.44+k*L.pick(7.43,15.61,24)
                    L.rect((x,s*151.69,z0),w-9.16,1.27,Iron,Y*s)
                L.box((x,s*152.14,178.71),(43.61,3.81,6.71),Gasket)
                L.box((x,s*154,178.71),(32,3.1,3.91),Steel,L.pick(.59,0,0))
        L.rect((-421,s*152.11,227.16),202,49,'fire',Y*s)
        L.rect((3,s*152.13,227.1),171,39,'rescue',Y*s)
        if L.hi:
            L.box((-507.21,s*145.61,104.31),(68.71,6.41,78.46),AutoRed,2.13)
            L.rect((-508,s*149.13,102.41),37.71,45.21,'reflect',Y*s)
            for x0 in [-279,-81,71,218]:
                L.pin((x0,s*149.41,88),5.41,2.16,Gasket,Y*s,7)
                L.disc((x0,s*151.71,88),4.3,Amb,Y*s,7)
            L.pipe([(84,152.41*s,61),(84,s*162.11,51),(211,s*162.11,51),(211,s*152.41,61)],2.31,Iron,6)
    # Forward-control cab, a single piece of curved glazing and broad pillars.
    L.box((364,0,167.41),(267.41,293,16.11),m,L.pick(1.41,0,0))
    L.box((377.61,0,297.16),(298,293.37,21.31),AutoRed,L.pick(4.64,0,0))
    L.box((377.31,0,308.74),(289,277,8.64),Reinforced,L.pick(1.76,0,0))
    screen(L,(549,0,164.41),(522.31,0,293.61),132.13,132.13,9.81)
    L.box((246,0,228.44),(29,289,135.17),m,L.pick(2.61,0,0))
    for s in [-1,1]:
        corners=[(522.31,s*132.13,293.61),(495.41,s*146.31,293.61),
                 (495.41,s*146.31,164.41),(549,s*132.13,164.41)]
        n=unit((.37,s,.07))
        glasspanel(L,corners,n,CabGlass,2.71)
        L.pipe([corners[0],corners[3]],5.31,m,L.pick(8,5,4))
        L.box((495.41,146.31*s,226.61),(9.71,8.31,133.7),m)
        for x,w in [(307,98),(425.41,132.01)]:
            p=[(x+w*.5,s*146.31,291),(x-w*.5,s*146.31,291),(x-w*.5,s*146.31,171),(x+w*.5,s*146.31,171)]
            glasspanel(L,p,Y*s,CabGlass,2.11)
            if L.mid:
                L.box((x,s*147.61,204.31),(w,3.61,6.64),Iron)
        L.box((355.76,s*146,229),(14.31,9.34,133),m)
        L.rect((443.71,s*149.64,127.13),57.41,46.21,orig('rescue').crop(.586,.122,.217,.752),Y*s)
        L.box((476.31,s*147.61,64.71),(127.71,4.71,15.61),Lime)
        if L.mid:
            sidemirror(L,(502.61,s*142.67,199.63),s,1.41,Gasket)
            L.box((446,s*147.81,76.21),(86.13,9.81,17.41),Iron,L.pick(1.11,0,0))
            L.box((446,s*151.34,71.81),(87.31,15.67,7.77),Steel,top=DeckSteel)
            L.box((420,s*149.16,165.41),(27.41,4.91,5.21),Iron)
            for x0 in (281.11,343.66):L.box((x0,148.31*s,164.91),(49,5.17,7.73),Lime)
            L.pipe([(402,s*149,170),(402,s*149,86),(511,s*149,86),(511,s*149,162)],1.26,Gasket,4)
            # Lightbar and front-left/right wing lights.
            L.box((493.51,89*s,316.16),(32.11,79.11,11.21),Gasket,L.pick(2.27,0,0))
            L.box((493.51,89*s,325.31),(27.71,76.21,11.61),CoolBlue,L.pick(2.61,0,0))
            L.box((508.11,89*s,326.11),(1.71,16.41,8.77),Glass)
            L.box((387.41,128.31*s,313.71),(134.41,11.61,11.81),Steel)
    # Air intake, low bumper, tow points and two banks of LED lamps.
    L.box((545.71,0,68.91),(32.61,283.17,48.31),Gasket,L.pick(4.89,0,0))
    L.box((550.71,0,127.71),(9.64,265.17,74.76),AutoRed,L.pick(2.33,0,0))
    L.rect((556.06,0,121.31),149.31,58.74,'grill')
    L.rect((556.81,0,148.71),143,27.61,'rescue')
    L.rect((562.34,0,69.31),134.43,31.41,'chevron')
    for s in [-1,1]:
        L.box((556.64,s*102.16,127.11),(8.64,51.61,51.17),Gasket,L.pick(2.26,0,0))
        L.rect((561.23,s*102.16,134.11),47.14,27.16,Head)
        L.rect((561.31,s*102.16,111.94),44.71,12.16,CoolBlue)
        L.box((561.81,s*98.11,67.1),(8.01,41.17,22.41),Steel,L.pick(2.23,0,0))
        if L.hi:
            L.pin((566.11,s*98.11,66.11),7.61,5.91,Iron,X,10)
            L.disc((572.31,s*98.11,66.11),5.79,Obsidian,X,10)
            for z0 in [104.41,116.11,128.21]:
                L.box((556.41,0,z0),(2.17,146,3.61),Steel)
    # Rear service access, storage lockers and side ladder.
    L.box((-549.31,0,69.46),(26.31,281,41.11),Iron,L.pick(3.1,0,0))
    L.box((-551.41,0,193.61),(7.16,270.61,207.71),m,L.pick(1.87,0,0))
    for k in range(3):L.rect((-555.38,0,123.51+67.81*k),264,67.84,'chevron',-X)
    L.box((-555,0,184.41),(7.11,149,109.11),Gasket,L.pick(1.47,0,0))
    L.rect((-558.81,0,184.41),141.71,101.41,'grill',-X)
    L.rect((-559,0,180.71),121.71,37.71,'rescue',-X)
    L.rect((-563,0,68.41),55.41,14.61,'license',-X)
    if L.mid:
        for s in [-1,1]:
            L.box((-555.41,s*92.61,121.13),(9.41,27.11,49.37),Iron,L.pick(1.41,0,0))
            L.rect((-560.33,s*92.61,121.13),23.17,45.77,Tail,-X)
            lamp(L,(-515,s*122,307),8.14,CoolBlue)
        ladder(L,(-567.74,107,48),253,180,False,Zinc,42,16,True)
        L.box((-322,0,322.61),(286.37,181.16,30.73),Reinforced,L.pick(5,0,0))
        L.rect((-322,0,338.43),173.31,278.36,'grate',Z,X)
        for s in [-1,1]:
            L.box((-121,116*s,321.41),(601,36.11,24.91),AutoRed,L.pick(2.41,0,0))
            L.pipe([(-505,128*s,308),(-505,128*s,340),(172,128*s,340),(172,128*s,326)],3.61,Steel,L.pick(7,4,4))
        L.box((74,0,321.44),(267.31,154.41,25.61),Reinforced,L.pick(3.33,0,0))
        for x in (4.11,138.41):
            L.pin((x,0,334.13),45.61,7.41,Iron,Z,L.pick(18,9,6))
            L.disc((x,0,341.81),38.64,Zinc,Z,L.pick(16,8,6))
            if L.hi:L.box((x,0,344.41),(9.31,47.41,6.61),Steel,1.21)
        if L.hi:
            for y in range(-4,5):L.box((-316,y*18,340.41),(284,4.71,4.91),Iron)
            for x in [-413,-187,91]:
                for s in [-1,1]:L.box((x,s*127.31,331.61),(12.11,14.71,22.74),Steel)
    nozzle(L)

WhiteHigh=paint('eae7cf',.44,.27,.42)
MODELS=dict(Van=panelvan,Rescue=rescue)
if __name__=='__main__':dockrun(MODELS)
