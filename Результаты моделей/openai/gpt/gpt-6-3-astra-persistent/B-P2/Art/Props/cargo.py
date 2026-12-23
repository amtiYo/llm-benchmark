"""Maritime freight, stamped cargo, barrels and timber pallets."""
from workshop import *

def corrugation(L,center,right,up,width,height,depth,repeat,steel,decals=()):
    """Pressed sheet with folded channels. UVs follow the whole panel so
    markings flow through the corrugation with no change in world scale.
    """
    center=v(center);normal=unit(np.cross(up,right))
    seq=[]
    if L.far or (not L.hi and abs(normal[2])>.95):
        seq=[(0,.35),(1,.35)]
    else:
        seq.append((0,0))
        for i in range(repeat):
            for t,q in [(.21,0),(.38,1),(.72,1),(.89,0)]:
                seq.append(((i+t)/repeat,q))
        seq+=[(1,0)]
    def at(u,w,d):
        return center+right*(u-.5)*width+up*(.5-w)*height+normal*d*depth
    for (a,e),(b,f) in zip(seq,seq[1:]):
        p=at(a,0,e);q=at(b,0,f)
        n=unit(np.cross(up,q-p))
        shade=.85+.15*max(e,f)
        L.face([p,q,q-up*height,p-up*height],steel,n,[(a,0),(b,0),(b,1),(a,1)],shade)
        for u,w,sx,sy,surf in decals:
            lo=max(u,a);hi=min(u+sx,b)
            if hi-lo<1.e-6:continue
            y0=e+(f-e)*(lo-a)/(b-a)
            y1=e+(f-e)*(hi-a)/(b-a)
            p0=at(lo,w,y0)+normal*.245
            p1=at(hi,w,y1)+normal*.245
            s,t=(lo-u)/sx,(hi-u)/sx
            L.face([p0,p1,p1-up*height*sy,p0-up*height*sy],surf,n,[(s,0),(t,0),(t,1),(s,1)],shade)
    if L.hi:
        for y in (0,1):
            # Spalled painted bottom ledge and paired hard rubber seals.
            tilt=up*(1-2*y)
            p=at(0,y,-.28)
            L.face([p,p+right*width,p+right*width+normal*(depth*1.4),p+normal*(depth*1.4)],fade(steel,.76),tilt)

def container(L):
    L.radius=32;L.strength=.35
    kind=L.name[3:]
    tint={'Blue':'47718b','Red':'a64935','Green':'6a7255'}[kind]
    steel=paint(tint,.66,.28,.84,tex='cargo')
    beam=paint(tint,.64,.27,.87)
    fadebeam=fade(beam,.84)
    decoration={
        'Blue':[(.053,.091,.336,.245,'brand'),(.79,.12,.17,.118,'serial')],
        'Red':[(.296,.26,.45,.347,'brand'),(.026,.079,.173,.129,'serial')],
        'Green':[(.071,.11,.182,.123,'serial'),(.79,.09,.091,.211,'hazard')]
    }[kind]
    for s in (-1,1):
        # Large side sheets. X runs along the container, +X is the door end.
        corrugation(L,(0,s*114.5,130.3),X*s,Z,585.6,238.4,4.36,21,steel,decoration)
        L.box((0,s*116.1,5.63),(599.6,11.56,11.26),fadebeam,0)
        L.box((0,s*116.39,253.46),(599.6,10.22,10.82),beam,0)
        for sign in (-1,1):
            L.box((sign*296.66,s*115.54,129.54),(12.47,12.68,257.24),beam,0)
            if L.mid:
                for z in [6.36,252.64]:
                    L.box((sign*295.25,s*114.54,z),(15.43,14.73,12.72),fadebeam,0)
                    L.disc((sign*295.21,s*121.99,z),4.63,Obsidian,Y*s,L.pick(9,4,4),ry=2.1)
                    L.disc((sign*303.04,s*114.8,z),3.41,Obsidian,X*sign,L.pick(9,4,4),ry=2.44)
                    if z>250:L.disc((sign*295.44,s*114.44,259.09),4.21,Obsidian,Z,L.pick(9,6,6),ry=2.13)
            if L.hi:
                for z in (29.16,220.12):
                    L.pin((sign*296.66,s*121.6,z),1.03,.49,Galv,Y*s,sides=6)
        if L.hi:
            for j in range(8):
                x=-268+j*73.5
                q=x+L.r.uniform(-11,11)
                L.disc((q,s*121.94,5.62),2.81,Primer,Y*s,7,ry=1.36)
                L.disc((q,s*121.99,5.72),1.32,Iron,Y*s,6,ry=.89)
        for z in (5.62,253.24):L.box((s*296.9,0,z),(9.7,223.21,11.11),beam,0)
    corrugation(L,(0,0,252.77),X,-Y,590,225.96,2.77,20,steel)
    L.rect((0,0,1.43),599,232,fadebeam,-Z)
    corrugation(L,(-293.44,0,129.37),Y,Z,224.61,238.51,5.81,9,steel,
                [(.19,.62,.49,.136,'brand')] if kind!='Green' else [])
    # Two double-sealed back doors. Keep latches distinct from central crease.
    for s in (-1,1):
        L.box((295.18,s*54.36,129.74),(4.81,107.86,237.8),steel,0)
        L.box((298.43,s*1.81,129.71),(3.48,2.69,237.81),Gasket)
        if L.mid:
            for sign in (-1,1):
                y=s*(54.4+sign*48.74)
                L.box((298.19,y,129.7),(3.12,6.65,237.26),beam)
            for z in (17.03,72.63,127.51,187.54,242.29):
                L.box((298.09,s*54.41,z),(3.11,100.63,10.11),beam,0)
            for z in ((43.8,98.61,157.04,215.28) if L.hi else ()):
                L.box((297.61,s*54.41,z),(3.13,87.29,37.67),fade(beam,.95),0)
            for delta in (-28.7,28.7):
                y=s*54.41+delta
                L.rod((301,y,10.31),(301,y,248.11),1.71,Galv,L.pick(7,4,4))
                for z in ((24.13,123.67,232.19) if L.hi else ()):
                    L.box((300.54,y,z),(4.98,7.16,8.18),Steel,0)
                L.box((302.18,y,86.99),(3.19,7.17,10.44),Iron)
                if L.hi:
                    L.rod((302.14,y,85.16),(302.14,y-copysign(24.68,delta),84.31),1.16,Galv,7)
                    L.box((302.18,y-copysign(21.33,delta),84.33),(3.47,4.12,8.76),Steel)
                    L.pin((303.82,y-copysign(21.33,delta),84.68),.98,.39,Iron)
                    L.box((300.62,y,241.53),(4.94,8.14,9.82),Iron)
            for z in ((29.14,92.67,166.78,229.32) if L.hi else (29.14,229.32)):
                y=s*102.1
                L.box((299.84,y,z),(3.14,21.32,6.67),Steel)
                if L.hi:
                    L.rod((300.81,s*109.84,z-5.67),(300.81,s*109.84,z+5.67),2.17,Pewter,6,caps=False)
                    L.pin((301.44,s*95.87,z),1.12,.51,Bolt)
        L.rect((299.51,s*54.41,215.09),48.39,16.91,'serial',X)
        if s==1:
            L.rect((299.61,s*54.47,48.26),29.31,29.88,'hazard',X)
            L.rect((299.64,s*54.41,152.63),46.11,15.91,'brand',X)
        else:
            L.rect((299.61,s*55.61,159.42),28,18.64,'warning',X)
            L.rect((299.61,s*45.22,39.13),18,17.42,'tag',X)
            L.rect((299.61,s*66.42,39.13),18,17.42,'freight',X)

def barrel(L):
    L.radius=12;L.strength=.36
    fuel=L.name=='KitFuel'
    color='b9442f' if fuel else '41637a'
    steel=paint(color,.62,.37,.84,tex='drum')
    rim=paint(color,.49,.48,.76)
    lip=fade(rim,.78)
    r=28.71
    n=L.pick(24,14,9)
    profile=[(0,28.09),(.67,29.42),(1.72,29.42),(2.34,r),(25.41,r),(26.87,29.33),(28.01,29.56),
             (29.71,r),(57.21,r),(58.69,29.49),(59.88,29.51),(61.21,r),(86.72,r),(87.44,29.52),
             (88.56,29.46),(89,28.74),(89,27.53),(87.61,27.01)]
    if not L.hi:profile=[(0,29.27),(1.72,r),(26.77,r),(27.94,29.47),(29.13,r),(58.1,r),(59.73,29.41),(61,r),(88,r),(89,29.16)]
    if L.far:profile=[(0,r),(89,r)]
    L.lathe(O,profile,steel,n)
    # Contrasting identification band and rolled seams.
    if L.mid:
        for z0,z1 in [(32.11,33.18),(54.84,55.86)]:
            L.lathe(O,[(z0,r+.056),(z1,r+.056)],fade(Cream,.85),n,caps=False)
        if L.hi:
            L.lathe(O,[(2.54,r+.061),(3.57,r+.061)],lip,n,caps=False)
            L.lathe(O,[(84.9,r+.05),(85.86,r+.05)],lip,n,caps=False)
            L.disk(np.stack([az(a)*26.87+Z*87.66 for a in np.linspace(0,tau,n,endpoint=False)]),Z,rim)
            for s in (-1,1):
                size=4.86 if s==1 else 2.86
                p=v((0,s*17.84,87.58))
                L.pin(p,size,1.04,Iron,Z,12)
                L.pin(p,size*.81,1.39,Galv,Z,12)
                L.pin(p,size*.72,1.72,lip,Z,7)
                L.pin(p,size*.53,1.82,Steel,Z,8)
                L.box((0,s*17.84,89.64),(size*.24,size*.95,.41),Iron)
        for theta in (0,pi):
            a,h=np.meshgrid(np.linspace(-.31,.31,L.pick(7,4,3)),[0,1])
            P=np.stack([np.cos(theta-a)*(r+.12),np.sin(theta-a)*(r+.12),53.83-19.51*h],axis=-1)
            L.grid(P,'diesel' if fuel else 'tag')
            if L.hi:
                pos=az(theta)
                L.rect(pos*28.74+Z*76.77,11.32,4.57,'serial',pos)

def palletBody(L,wide=120,depth=80,z=0):
    dx=wide/120;dy=depth/80
    with L.at((0,0,z)):
        if L.far:
            L.box((0,0,7.51),(wide,depth,15),fade(Wood,.92));return
        for j,y in enumerate((-34,0,34)):
            L.box((0,y*dy,1.12),(wide,12*dy,2.24),woodcut(16+j),L.pick(.19,0,0))
            for i,x in enumerate((-53,0,53)):
                L.box((x*dx,y*dy,6.42),(13.81*dx,12.1*dy,8.63),woodcut(i+43*j),L.pick(.27,0,0))
        for i,x in enumerate((-53,0,53)):
            L.box((x*dx,0,11.72),(13.93*dx,depth,2.21),woodcut(100+i),L.pick(.19,0,0))
        for i,y in enumerate((-33,-16,0,16,33)):
            d=14 if i%2==0 else 10.1
            L.box((0,y*dy,13.89),(wide,d*dy,2.21),woodcut(190+i),L.pick(.19,0,0))
            if L.hi:
                for x in (-53,0,53):
                    for j in [-1,1]:
                        L.disc(((x+j*2.7)*dx,(y+j*2.14)*dy,15.02),.39,Iron,Z,6)
        if L.hi:
            for side in (-1,1):
                L.rect((side*(wide*.5-.03),0,6.48),7.42,3.98,'serial',side*X)

def pallet(L):
    L.radius=9.87;L.strength=.38
    palletBody(L)

def timber(L):
    L.radius=17;L.strength=.4
    if L.far:
        L.box((0,0,49.46),(105,119,98.87),Wood)
        L.rect((52.71,0,52.61),31,31,'crate')
        return
    L.box((0,0,51.57),(98,112,86.76),fade(Wood,.97),L.pick(.42,0,0))
    for sign in [-1,1]:
        L.box((0,sign*44.81,4.31),(104,13.71,8.62),woodcut(112+sign),L.pick(.46,0,0))
        # Battened lid with thin steel bands.
        L.box((sign*41.4,0,96.92),(11.22,118.88,4.11),woodcut(49+sign),L.pick(.21,0,0))
        L.box((0,sign*54.24,96.61),(72.92,10.71,3.42),woodcut(21+sign),L.pick(.18,0,0))
        for side in [-1,1]:
            L.box((sign*50.91,side*52.58,51.54),(4.18,13.67,86.82),woodcut(20+sign*3+side),L.pick(.23,0,0))
            L.box((sign*42,side*57.64,51.54),(13.26,4.6,86.82),woodcut(70+sign*3+side),L.pick(.23,0,0))
        for j,z in enumerate([14.11,89.41]):
            L.box((sign*50.86,0,z),(4.12,91.4,11.52),woodcut(j*50+sign),L.pick(.27,0,0))
            L.box((0,sign*57.74,z),(70.62,4.43,11.5),woodcut(j*40+sign),L.pick(.19,0,0))
        L.beam((-35.87,sign*57.74,20.18),(35.87,sign*57.74,83.67),10.85,4.22,woodcut(60+sign),L.pick(.22,0,0),normal=Y)
        L.rect((49.13*sign,0,53.01),33.8,33.91,'crate',X*sign)
        if L.hi:
            for j,z in enumerate([14.11,89.41]):
                for side in [-1,1]:
                    L.box((53.31*sign,52.42*side,z),(1.07,13.61,8.9),Steel,.26)
                    L.box((48.81*sign,59.86*side,z),(9.36,.76,8.94),Steel,.16)
                    for k in (-1,1):
                        L.pin((53.71*sign,(52.21+k*3.86)*side,z),.89,.43,Iron,sign*X,6)
            for side in [-1,1]:
                y=side*33.83
                L.box((sign*49.91,y,59.73),(1.82,12.41,5.61),Iron,.21)
                L.pipe([(50.88*sign,y-4.41,59.71),(53.54*sign,y-4.41,54.61),
                        (53.61*sign,y+4.41,54.61),(50.88*sign,y+4.41,59.71)],.71,Galv,sides=6)
            L.rect((sign*49.14,-31.63,36.46),14.7,8.61,'serial',sign*X)
    for x in [-23.64,23.64]:
        L.strip([(x,-49.67,7.99),(x,-59.61,8.11),(x,-60.16,11.06),(x,-60.16,95.54),(x,-54.81,99.26),(x,54.81,99.26),
                 (x,60.16,95.54),(x,60.16,11.07),(x,59.42,8.32),(x,50.43,7.92)],3.49,Iron,cross=X,flip=True,back=True)
        if L.hi:
            for sign in (-1,1):L.box((x,sign*60.11,53.18),(4.56,1.12,5.72),Galv,.18)

def stack(L):
    L.radius=19;L.strength=.39
    palletBody(L,127.43,109.86)
    if L.far:
        L.box((0,0,62),(123,104,96),'box')
        L.box((0,0,118.28),(123,104,22),Field)
    else:
        for j in range(2):
            for ix in range(2):
                for iy in range(2):
                    x=-30.7+61.42*ix
                    y=-26.34+52.68*iy
                    z=38.66+47.31*j
                    a=L.r.uniform(-1.32,1.32)
                    tint=paint(L.r.choice(['faf1e8','d6cebc','f0e2c6','f9edde']),.86,0,.62,tex='box')
                    L.box((x,y,z),(60.84,52.33,47.26),tint,L.pick(.74,0,0),angles=(0,0,a))
        # A folded shelter sheet over the freight.
        def fold(x,y,z,a):
            wave=.71*np.sin(7*a+.13*z)+.61*np.cos(5*a+.07*z)+.42*np.cos(11*a+.08*z)
            return x+wave*np.cos(a),y+wave*np.sin(a),z+1.24*np.sin(5*a)+.52*np.cos(13*a)
        levels=[(107,58.4,48.41),(110.3,61.93,52.37),(114.8,62.12,52.84),(120.11,61.91,52.7),
                (123.25,61.33,52.55),(126.47,59.94,51.78),(129.02,54.11,46.94)]
        L.loft(levels if L.hi else levels[::2],cloth('63684f'),n=L.pick(20,12,8),shape=.34,deform=fold)
    for j in (-1,1):
        x=j*33
        L.strip([(x,-54.8,12.61),(x,-54.6,117.38),(x,-51.8,126.41),(x,-45.14,129.68),
                 (x,45.72,129.68),(x,51.38,127.09),(x,54.64,120.17),(x,54.64,12.61)],4.81,
                cloth('a57636'),cross=X,flip=True,back=True)
        y=j*29
        L.strip([(-63.13,y,12.61),(-63.13,y,118.19),(-58.12,y,127.75),(-52,y,130.24),
                 (52,y,130.24),(59.11,y,127.51),(63.19,y,119.44),(63.19,y,12.61)],4.86,
                cloth('a57636'),cross=Y,back=True)
        if L.hi:
            for sign in (-1,1):
                L.box((sign*63.34,y,61.12),(2.07,6.74,9.49),Pewter,.41)
                L.box((sign*64.48,y,60.51),(1.23,4.35,5.45),Iron)
                L.rod((sign*64.91,y-3.52,64.16),(sign*64.91,y+3.52,64.16),.92,Galv,6)

MODELS=dict(Red=container,Blue=container,Green=container,Fuel=barrel,Drum=barrel,Pallet=pallet,Timber=timber,Stack=stack)
if __name__=='__main__':run(MODELS)
