"""Portal crane. Paired rail bogies, rotating machinery deck, tall A-frame,
working truss, reeved block and bronze glazing on the operator's cab."""
from ironworks import *

def bogie(L,p):
    with L.at(p):
        L.box((0,0,9.44),(151,299,18.88),Iron,L.pick(3.41,0,0))
        L.box((0,0,76.37),(172,283,88.91),Yellow,L.pick(5.14,0,0))
        for t in [-1,1]:
            if L.mid:
                L.box((0,t*129.76,55.41),(178.71,18.37,99.17),Reinforced)
                L.rod((-82,t*73.71,51),(82,t*73.71,51),49.61,Iron,L.pick(14,7,5))
            for s in [-1,1]:
                if L.mid:
                    L.pin((s*85.71,t*71.73,61.61),30.71,7.21,Reinforced,X*s,L.pick(12,7,5))
                    L.pin((s*92.81,t*71.73,61.61),12.71,6.11,Zinc,X*s,L.pick(8,5,4))
                if L.hi:
                    for j in range(5):
                        a=tau*j/5
                        L.pin((s*93.11,t*71.73+20.1*cos(a),61.61+20.1*sin(a)),2.41,3.01,Galv,X*s,6)
            L.rect((t*86.31,0,107.01),231.41,22.17,'chevron',X*t)
            if L.hi:
                L.pin((0,t*132.71,62.11),33.74,24.13,Zinc,Y*t,10)
                L.pin((0,t*152.41,62.11),29.17,12.41,Gasket,Y*t,11)
                L.rect((t*86.54,0,57.61),42.71,42.71,'hazard',X*t)

def joint(L,p,r,wide,axis=Y,tint=Iron):
    L.rod(v(p)-axis*wide*.5,v(p)+axis*wide*.5,r,tint,L.pick(14,7,5))
    if L.mid:
        for s in [-1,1]:
            q=v(p)+s*axis*(wide*.5)
            L.pin(q,r*.77,r*.21,Zinc,axis*s,L.pick(10,6,5))
            if L.hi:L.pin(q+s*axis*r*.18,r*.44,r*.17,Iron,axis*s,8)

def portal(L):
    L.radius=91;L.strength=.32
    # Ground contact centered at the two pairs of trolley drives.
    for s in [-1,1]:
        x=s*618
        for t in [-1,1]:
            bogie(L,(x,t*467,0))
            a=v((x-s*21,t*466,226))
            b=v((s*304,t*286,1186))
            v1=unit(b-a)
            L.beam(a,b,144,167,Yellow,L.pick(5.13,0,0),normal=X)
            if L.mid:
                # Banding and inspection patches around the loaded sections.
                for k,sty in [(0.063,Mustard),(.41,Yellow),(.94,Mustard)]:
                    pos=blend(a,b,k)
                    L.beam(pos-15*v1,pos+15*v1,153,176,sty,normal=X)
                L.box((x-s*14,t*464,236),(181.71,191.71,39.71),Mustard)
                if L.hi:
                    for ds in (-1,1):
                        for dt in (-1,1):
                            offset=v((ds*76,dt*82,0))
                            bolt(L,offset+v((x-s*14,t*464,255)),Z,5.66)
                    # Flanged vertical edges catch light on all four legs.
                    u=unit(np.cross(X,v1));n=np.cross(v1,u)
                    for dx in [-1,1]:
                        off=n*(81.61*dx)
                        L.beam(a+off,b+off,164,9.34,Yellow,normal=n)
                    q=blend(a,b,.24)+n*s*88
                    L.rect(q,98.71,117.33,'service',n*s,up=v1)
                    for j in range(5):
                        anchor=blend(a,b,.136+.17*j)+n*s*86.37
                        for k in (-1,1):
                            L.pin(anchor+u*k*69.21,3.54,4.84,Mustard,n*s,6)
                L.beam(blend(a,b,.54),(s*262,t*86,1207),54.43,67.43,Yellow)
        L.box((x,0,164.31),(161.71,1284.01,96.62),Yellow,L.pick(5.31,0,0))
        L.box((x,0,213.44),(168,1284.16,12.41),Mustard)
        L.rect((x+s*81.16,0,166.11),282.67,56.41,'stripe',X*s)
        if L.mid:
            L.box((x,s*14,266.21),(131.11,306.63,106.27),SteelBlue,L.pick(2.69,0,0))
            grille(L,(x+s*66.13,14*s,273.71),154.21,61.77,X*s)
            L.rect((x+s*66.41,-92,274.11),37.41,37.41,'hazard',X*s)
            L.box((x,s*14,321.33),(139,317,10.43),Zinc)
            if L.hi:
                e=x-62*s
                conduit(L,[(e,s*117,303),(e-43*s,s*126,306),(e-61*s,313*s,249),(e+25*s,371*s,206)],10.46,Iron,False)
        # Upper longitudinal girders and diagonal portal knee braces.
        girder(L,(s*297,-417,1186),(s*297,417,1186),117,142,Yellow)
        girder(L,(-397,s*286,1186),(397,s*286,1186),107,137,Yellow)
        for t in [-1,1]:
            L.beam((s*434,t*371,734),(s*91,t*289,1186),67,77,Yellow,L.pick(2.61,0,0))
    deck(L,(0,0,1255),914,857,38,Mustard)
    if L.mid:
        wraprail(L,(0,0,1275),893,838)
        ladder(L,(469,39,227),1043,0,True,Zinc,49,0)
        if L.hi:
            for j,z in enumerate([478,794,1094]):
                for s in [-1,1]:
                    tie(L,(469,s*24+39,z),(525-82*j,s*(413-56*j),z),9.74,Iron,True)
            L.box((504,39,218),(185,124,11),SteelBlue)
            L.box((-618,288,254),(112,104,74),Mustard)
            L.rect((-674.41,288,254),67,31,'warning',-X)
    # Large slew bearing.
    n=L.pick(30,18,11)
    L.lathe(O,[(1270,374),(1317,370),(1351,335),(1409,341),(1431,386),(1473,387)],Reinforced,n,flat=True)
    if L.mid:
        for z,r in [(1301,374),(1364,349),(1417,378)]:
            L.lathe(O,[(z,r),(z+13,r)],Pewter,n,caps=False)
        if L.hi:
            for a in np.linspace(0,tau,28,endpoint=False):
                L.box(az(a)*349+1372*Z,(16.63,24.11,41.41),Iron,angles=(0,0,degrees(a)))

def shelter(L,p):
    with L.at(p):
        L.box((0,0,30.61),(252.36,193.17,61.22),Sea,L.pick(6.14,0,0))
        lower=[(125,-95,54),(125,95,54),(-123,95,54),(-123,-95,54)]
        upper=[(161,-95,245),(161,95,245),(-123,95,245),(-123,-95,245)]
        for j in range(4):
            k=(j+1)%4
            points=v([upper[j],upper[k],lower[k],lower[j]])
            norm=unit(np.cross(points[3]-points[0],points[1]-points[0]))
            # Glass and metal seals set back from the corner pillars.
            L.face(points,Window,norm,[(1,0),(0,0),(0,1),(1,1)])
            tie(L,points[0],points[3],12.87,Painted,True)
            tie(L,points[2],points[3],10.37,Painted,True)
            if L.mid:
                q0=(points[0]+points[1])*.5
                q1=(points[2]+points[3])*.5
                tie(L,q0,q1,7.86,Pewter,True)
                if j!=2:
                    tie(L,blend(points[0],points[3],.69),blend(points[1],points[2],.69),7.51,Pewter,True)
            if L.hi:
                for s in (.05,.95):
                    p0=blend(points[0],points[1],s)
                    p1=blend(points[3],points[2],s)
                    L.beam(p0,p1,5.17,4.11,Iron,normal=norm)
        L.box((16,0,251.61),(314,216,20.13),Reinforced,L.pick(2.11,0,0))
        L.box((16,0,262.11),(304,207,6.51),Ivory)
        L.rect((126.41,0,31.14),156.31,31.67,'stripe')
        if L.mid:
            L.box((-51.11,0,287.71),(112,91,46.13),Offwhite,L.pick(2.61,0,0))
            grille(L,(-51,45.83,287.81),86,27,Y)
            lamp(L,(101,61,267),9.74,GoldGlow)
            door(L,(-124,0,0),106,231,Painted,-X,True)
        if L.hi:
            # Panoramic cabin wipers, service mirror and headlamps.
            for s in (-1,1):
                L.pipe([(128,s*47,56),(141,s*63,112),(150,s*21,161)],2.14,Iron,5,caps=False)
                L.pipe([(135,s*61,77),(143,s*47,121),(152,s*33,168)],2.56,Gasket,5,caps=False)
                L.box((129,s*68,35),(9.71,31,23),Gasket)
                L.rect((134,s*68,35),27.23,18.71,Head)
                L.pipe([(119,93*s,76),(131,131*s,85),(151,142*s,125)],3.41,Reinforced,5)
                L.box((151,142*s,140),(8.11,27.14,51.61),Iron,1.81)
                L.rect((146.61,142*s,140),23.31,47.41,Window,-X)
            L.pin((-101,-63,260),3.94,114,Iron,Z,6)

def upperdeck(L):
    # The upper deck projects over the base for a bank of counterweights.
    deck(L,(-158,0,1503),1268,856,82,Yellow)
    if L.mid:
        for x in [-196,-389,-664,94,312]:
            L.box((x,0,1456),(24,821,39),Mustard)
        L.box((-271,0,1563),(522,766,49),Mustard)
        railing(L,[(463,-416,1544),(-782,-416,1544),(-782,416,1544),(133,416,1544)],Painted)
    for j in range(3):
        L.box((-677,0,1607+121*j),(221,711,116),fade(Yellow,.91+.045*j),L.pick(4.44,0,0))
    L.rect((-788.61,0,1734),291,94,'stripe',-X)
    blocks(L,(-286,0,1576),511,484,334,paint('dcac4c',.56,.39,.68,'clad'))
    for s in (-1,1):
        L.rect((-273,243.81*s,1808),354,90,'pelago',s*Y)
        L.rect((-684,356.71*s,1774),132,132,'numeral',s*Y)
        if L.mid:
            grille(L,(-186,243.89*s,1678),172.41,73.64,Y*s)
            door(L,(-489,s*243,1591),83,188,SteelBlue,Y*s,False)
            L.box((-338,0,1932),(361,396,21),Mustard)
            if L.hi:
                L.box((-383,s*286,1611),(138,73,125),Reinforced,3.33)
                grille(L,(-382,s*323,1614),112,92,Y*s)
                L.lathe((-386,s*291,1672),[(0,21.36),(31.11,26.86)],Pewter,9)
                L.box((-177,146*s,1971),(124,87,73),Zinc,3.61)
                grille(L,(-177,190*s,1971),97,43,Y*s)
        # Winches. The broad winding is a textured drum between two cheeks.
        L.box((66,s*118,1604),(171,178,112),Mustard,L.pick(3.76,0,0))
        L.rod((66,s*41,1717),(66,s*195,1717),84.31,WireRope,L.pick(16,9,6))
        for q in [41,191]:
            L.pin((66,s*q,1717),99.71,11.31,Reinforced,Y*s,L.pick(16,9,6))
            if L.hi:
                L.pin((66,s*q,1717),44.71,17.31,Galv,Y*s,12)
                L.pin((66,s*q,1717),31.71,23.31,Iron,Y*s,11)
    # Glazed operator cab and exposed stair to the upper station.
    L.box((306,327,1651),(283,235,216),paint('dcac4c',.56,.39,.68,'clad'),L.pick(4.37,0,0))
    shelter(L,(319,332,1758))
    if L.mid:
        grille(L,(302,445.11,1659),173,116,Y,Mustard)
        L.rect((448,327,1641),112,112,'hazard',X)
        for s in [-1,1]:
            tie(L,(-50,335+51*s,1547),(179,335+51*s,1744),12.41,Iron,True)
        for j in range(11):
            L.box((-37+20.61*j,335,1551+18.47*j),(25.17,112,7.81),Steel,top=DeckSteel)
        railing(L,[(-51,396,1548),(58,396,1651),(174,396,1758)],Painted)
        for s in [-1,1]:
            L.rect((-362,429*s,1504),304,67,'stripe',Y*s)

def pylon(L):
    # A-frame apex just below the main beacon.
    for s in [-1,1]:
        rear=v((-549,271*s,1563));front=v((102,233*s,1542));top=v((-236,133*s,3766))
        L.beam(rear,top,71.34,98.63,Yellow,L.pick(3.11,0,0),normal=Y)
        L.beam(front,top,65.37,91.14,Yellow,L.pick(3.11,0,0),normal=Y)
        a=np.linspace(0,1,L.pick(8,6,4))[:,None]
        p0=rear+(top-rear)*a
        p1=front+(top-front)*a
        braces(L,p0,p1,Mustard,24.81,offset=1)
        if L.mid:
            for j in range(1,len(a)-1):
                tie(L,p0[j],p1[j],17.94,Yellow,True)
            tie(L,rear+Z*112,v((-713,s*287,1896)),21.71,Iron,True)
            L.beam((-716,s*277,1781),top,14.31,14.31,Reinforced)
            if L.hi:
                # Emergency access line follows a chord of the tower.
                q=unit(top-rear)
                line=blend(rear,top,.18)
                for dy in [-1,1]:tie(L,line+dy*Y*22-X*48,top+dy*Y*22-X*48,5.11,Galv)
                for off in np.arange(0,np.linalg.norm(top-line),34):
                    a=line+q*off-X*48
                    tie(L,a-Y*22,a+Y*22,3.21,Pewter)
    for j,t in enumerate([.21,.51,.73,.92]):
        a=v((-549,271,1563))
        q=blend(a,(-236,133,3766),t)
        tie(L,q,q*v((1,-1,1)),47.36,Yellow,True)
        if j==1 or j==3:
            L.box(q*v((1,0,1)),(132,q[1]*2+66,16.01),Mustard,top=DeckSteel)
            if L.mid:wraprail(L,q*v((1,0,1))+8.41*Z,124,q[1]*2+49,Painted)
    L.box((-235,0,3754),(186,386,94),Yellow,L.pick(4.16,0,0))
    joint(L,(-233,0,3788),66.71,422)
    if L.mid:
        L.pin((-281,151,3794),9.73,76.44,Zinc,Z,7)
        lamp(L,(-281,151,3866),14.71)
        for s in [-1,1]:
            L.rect((-236,195*s,3756),156,56,'stripe',s*Y)

def boom(L):
    # Four main tapered chords with Warren diagonals and transverse frames.
    root=v((227,0,1736))
    head=v((3342,0,3526))
    axis=unit(head-root)
    up=np.cross(axis,Y)
    k=L.pick(16,13,9)
    t=np.linspace(0,1,k+1)
    distance=np.linalg.norm(head-root)
    h=np.interp(t,[0,.09,.19,.68,.89,1],[68,211,284,244,171,87])
    w=np.interp(t,[0,.21,.76,1],[161,166,118,61])
    c=blend(root,head,t[:,None])
    lower=c-up*(.3*h[:,None])
    upper=c+up*(.7*h[:,None])
    chords=[]
    for s in [-1,1]:
        # Pivot clevises, two large axles and wear plates.
        L.box((223,s*153,1641),(214,83,194),Yellow,L.pick(6.47,0,0))
        joint(L,(227,s*156,1736),71.61,111.31)
        low=lower+s*w[:,None]*Y
        high=upper+s*.76*w[:,None]*Y
        chords.append((low,high))
        for path in [low,high]:
            L.pipe(path,18.61,Yellow,L.pick(7,5,4),caps=True)
        braces(L,low,high,Yellow,L.pick(18,19,21),offset=0)
        for j in range(0,k+1):
            if j%2==0 or L.hi:
                tie(L,low[j],high[j],13.41,Mustard,True)
        if L.mid:
            q=low+Y*33*s
            if s==1:
                L.strip(q,73.61,DeckSteel,Y,back=True)
                railing(L,q+Y*34,Painted,93,222,True)
            for j in [k-4]:
                pos=c[j]+w[j]*s*Y+up*37
                angle=degrees(atan2(axis[2],axis[0]))
                L.box(pos,(366,14.81,96.44),Mustard,angles=(0,-angle,0))
                L.rect(pos+s*Y*7.61,362.41,91.26,'pelago',Y*s,up=up)
        if L.hi:
            for j in range(2,k,3):
                L.pin(low[j]+s*14.37*Y,22.11,4.31,Reinforced,Y*s,8)
                L.pin(low[j]+s*18.41*Y,11.81,5.64,Zinc,Y*s,7)
    for i in [0,1]:
        left,right=chords[0][i],chords[1][i]
        braces(L,left,right,Yellow if i==1 else Mustard,L.pick(14,14,17),offset=i)
        for j in range(0,k+1,L.pick(1,2,3)):tie(L,left[j],right[j],17.11,Yellow,True)
    # Set of tension stays and the main lifting ropes. Each line is attached
    # to one of the projecting truss crossmembers or a drive sheave.
    for s in (-1,1):
        hi=chords[1][0 if s<0 else 1]
        top=v((-230,184*s,3844))
        for j in [round(.57*k),round(.87*k)]:
            d=hi[j]+Z*12.7
            tie(L,top,d,L.pick(9.71,11.64,16.81),Reinforced)
            if L.mid:
                tie(L,blend(top,d,.34),blend(top,d,.39),17.86,Zinc)
                joint(L,d,26.11,53.01,axis=Y)
        start=v((-234,51*s,3852))
        L.pipe([(102,112*s,1748),(-176,76*s,3788),start,(3342,49*s,3601)],4.46,Iron,L.pick(6,4,3))
    L.box(head,(139,181,106),Yellow,L.pick(4.71,0,0))
    joint(L,head,76.37,217)
    if L.mid:
        L.rect(head+111*Y,71.33,71.33,'numeral',Y)
        L.pin(head+Z*64,7.43,74,Iron,Z,7)
        lamp(L,head+Z*135,12.31)
    # Hanging block and forged hook.
    center=v((3342,0,1794))
    for s in [-1,1]:
        for dx in ([-52,52] if L.mid else [0]):
            tie(L,head+v((dx,s*39,0)),center+v((dx*.84,s*31,24)),L.pick(5.4,7.4,10.6),Gasket)
    joint(L,center+Z*17.41,61,137)
    L.box(center-28*Z,(134,121,123),Yellow,L.pick(9.47,0,0))
    if L.mid:
        for s in [-1,1]:
            L.rect(center-35*Z+61*s*Y,126,56,'stripe',Y*s)
            L.rect(center-35*Z+67.81*s*X,111,56,'stripe',X*s)
    L.pin(center-Z*87,34,41,Iron,-Z,L.pick(14,8,5))
    p=[(0,0,-114),(0,0,-143),(35,0,-177),(39,0,-207),(13,0,-238),(-22,0,-235),(-49,0,-206),(-49,0,-172)]
    L.pipe(v(p)+center,[19,18.41,21,21.41,19.91,17.41,13.89,4.11],Rusty,
           L.pick(9,6,4),samples=L.pick(17,11,8))
    if L.hi:tie(L,center+v((-8,0,-142)),center+v((-45,0,-187)),5.16,Zinc)

def crane(L):
    portal(L)
    upperdeck(L)
    pylon(L)
    boom(L)

MODELS=dict(Crane=crane)
if __name__=='__main__':dockrun(MODELS)
