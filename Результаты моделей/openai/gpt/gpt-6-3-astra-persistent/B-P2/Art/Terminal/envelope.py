"""Rain-screen piers, retracting entry doors and independently breakable glass."""
from arches import *

def pane(L,G,y0,y1,base,cap,n=4,transom=True,warning=True):
    # Local +X faces outside. The main glazing is front-facing. A ceramic
    # warning band and the steel reveals remain visible from inside.
    if not callable(cap):
        z=float(cap)
        cap=lambda y,h=z:np.full_like(v(y),h)
    ys=bay(y0,y1,n);height0=min(cap(ys))
    G.collider((4,.5*(y0+y1),.5*(base+height0)),(6,y1-y0,height0-base))
    origin=G.r.uniform(0.,max(.0,1.-(y1-y0)/1499.))
    span=min((y1-y0)/1499.,.996)
    for j,(lo,hi) in enumerate(zip(ys[:-1],ys[1:])):
        q=bay(lo,hi,L.pick(3,2,1))
        z=cap(q)
        edge=cap(.5*(lo+hi))
        if edge>height0+6.:
            G.collider((4,.5*(lo+hi),.5*(edge+height0)),(6.,hi-lo,edge-height0))
        tint=GLASS.tint(.88+.19*sin((j+3)*1.47))
        u=origin+span*(1.-(q-y0)/(y1-y0))
        uv=np.stack([xyz(u,0,0)[...,:2],xyz(u,1,0)[...,:2]])
        # The sky band is at the top. Window groups share one horizon.
        G.grid([xyz(4,q,z),xyz(4,q,base)],tint,N=np.tile(X,(2,len(q),1)),uv=uv)
        if warning and L.mid:
            w=hi-lo
            for b in (-1,1):
                G.skin((4+b*.38,.5*(lo+hi),base+101.),w-2,4.7,fade(MILK,.77),X*b)
                if L.hi:
                    for m in (-1,1):
                        G.skin((4+b*.38,.5*(lo+hi)+m*.27*w,base+111.),w*.41,1.71,MILK,X*b)
        if j>0:
            L.box((2,lo,.5*(base+z[0])),(13.71,7.3,z[0]-base+6),LEAD)
            if L.hi:
                L.box((9,lo,.5*(base+z[0])),(4.4,6.41,z[0]-base+6),ALLOY)
    if transom:
        cross=base+(height0-base)*.686
        L.box((2,(y0+y1)*.5,cross),(14.,y1-y0,6.1),LEAD)
        if L.hi:L.box((9.3,(y0+y1)*.5,cross),(2.71,y1-y0,4.67),ALLOY)
    if L.mid:
        for i in [y0,y1]:L.box((2,i,.5*(base+cap(i))),(17,11,cap(i)-base+5),MID)
        L.box((1,(y0+y1)*.5,base+2),(17,y1-y0+9,6.3),MID)

def lowbay(g,name,p,yaw,w,count,plinth=57,shade=0):
    L=g.piece(name)
    G=g.piece('Pane'+name,'Pane','Glass',name)
    with L.at(p,angles=(0,0,yaw)),G.at(p,angles=(0,0,yaw)):
        L.solid(-23,17,-w*.5,w*.5,0,plinth,CAST,L.pick(1.37,0,0))
        L.solid(-21,18,-w*.5,w*.5,352,DECK,WHITE,L.pick(1.57,0,0))
        for s in (-1,1):
            y=(w*.5-17.)*s
            L.box((0,y,205),(43,37,410),WHITE,L.pick(2.71,0,0))
            L.collider((0,y,204),(41,36,408))
        if L.mid:
            L.box((3,0,plinth),(54,w+1.,12.),MID,L.pick(1.14,0,0))
            L.box((1,0,363),(44,w+3.,8.),TEAL)
            L.box((4,0,12),(49,w+1.,21.),LEAD)
            if L.hi:
                L.box((22,0,398),(11,w+1.,11.),ALLOY)
                L.box((-22,0,397),(9.4,w+1.,16.7),CYPRESS)
        pane(L,G,-w*.5+35.,w*.5-35.,plinth+5.,352.,count,True,True)
        if shade and L.mid:
            # Vertical weathered cypress fins soften the late western light.
            for y in bay(-w*.5+48,w*.5-48,(count+1)*2):
                L.box((39,y,213),(54.,8.7,327.),timber(L),L.pick(1.17,0,0),angles=(0,0,28.))
            for z in [91.,324.]:
                L.box((27.,0,z),(29.,w-43.,4.7),MID)
        elif shade:
            for y in bay(-w*.5+48,w*.5-48,(count+1)*2):
                L.skin((38.,y,213.),326.,27.,timber(L),X,Y)

def vestibule(g,name,p,yaw,w,key,force=False):
    L=g.piece(name)
    with L.at(p,angles=(0,0,yaw)):
        # Open slider housings. The central void clears the entire doorway.
        for s in (-1,1):
            y=(w*.5-15.)*s
            L.box((0,y,205),(81,32,411),WHITE,L.pick(2.31,0,0))
            L.collider((0,y,205),(81,32,410))
            if L.mid:
                L.box((0,y-s*18,142),(47,7.93,284.),MID)
                L.box((16,y-s*24,145),(9.,7.,291.),LEAD)
                if L.hi:
                    L.box((43,y,136),(8.1,14.4,26.8),NAVY,1.27)
                    L.skin((47.29,y,137),12,16.,'qr')
                    L.pin((47.1,y,146),1.2,.51,LED,X,5)
        L.solid(-41.,42.,-w*.5,w*.5,278,DECK,CYPRESS)
        L.box((0,0,276),(91,w,14.),LEAD)
        if L.mid:
            L.box((-38.,0,279),(22,w+11.,16.4),STEEL)
            L.box((0,0,399),(88,w,30.),WHITE,L.pick(1.64,0,0))
            L.box((0,0,264),(57.,w-31.,11.),DARK)
            L.box((0,0,257),(17.,w-76.,3.8),GLOW)
            L.box((0,0,1.1),(63,w-37.,2.21),MID)
            if L.hi:
                for x in (-19,21):L.box((x,0,2.4),(3.1,w-39.,1.4),ALLOY)
                L.box((46.,0,279),(21.,43.,13.),STEEL,1.77)
                L.oval((54,0,274),(5.41,12.,5.9),DARKGLASS,n=8,k=5)
        width=min(324,w-73)
        sign(L,(48.,0,334),width,width*.25,key)
        back=key if key in ('gate1','gate2') else ('arrivals' if name=='Main' else 'tickets')
        sign(L,(-48.,0,334),width,width*.25,back,180)

def mural(g):
    L=g.piece('Mosaic')
    with L.at((178,1550,0),angles=(0,0,90)):
        L.solid(-29,21,-712,712,0,DECK,WHITE)
        # A metre-high tiled dado sits on the arcade side while the large
        # hand-set sailing mosaic faces the ticket counters in the hall.
        L.skin((-30.,0,205.),1268.,317.,orig('mural',.39,.11,.21),-X)
        if L.mid:
            for s in (-1,1):
                L.box((-31,0,205+s*162.),(11.,1293.,13.),CAST,L.pick(1.47,0,0))
                L.box((-31,639*s,205.),(11.,13.,321.),CAST,L.pick(1.47,0,0))
                L.box((23,694*s,209.),(27.,33.,414.),CAST,L.pick(2.13,0,0))
            L.box((22.,0,52.),(17.,1392.,104.),TILE)
            L.box((31.,0,108.),(23.,1393.,11.),LEAD)
            L.box((14.,0,381.),(49.,1417.,66.),WHITE)
            for s in (-1,1):
                sign(L,(29,s*481,241.),117,211,'lucia' if s>0 else 'vero',0,DARK,9,5,.06)
            if L.hi:
                for x in [-30.,25.]:L.box((x,0,388),(22.,1377.,7.14),COPPER)
    sign(L,(108,1578,247),516,129,'title',90,NAVY,9,4)

def upperframe(g,side):
    east=side=='East';x=652 if east else -1460
    yaw=0 if east else 180
    for i,(a,b,lift) in enumerate(WINGS):
        a0=max(a,-890.);b0=min(b,1550.)
        low,high=(a0,b0) if east else (-b0,-a0)
        label=side+['S','C','N'][i]
        L=g.piece('Top'+label,'Wall','Concrete',('Coffee' if east else ['LandSouth','Main','LandNorth'][i]))
        G=g.piece('PaneTop'+label,'Pane','Glass','Top'+label)
        with L.at((x,0,0),angles=(0,0,yaw)),G.at((x,0,0),angles=(0,0,yaw)):
            def h(y):return height(x,v(y)*(1 if east else -1),a,b,lift)
            top=lambda y:h(y)-17.
            archline=bay(low,high,L.pick(24 if i==1 else 12,13 if i==1 else 7,7 if i==1 else 4))
            L.stripbox(xyz(-17.,archline,h(archline)-21.),Z*29.,X*34.,LEAD)
            for yy in (low+13,high-13):
                ht=h(yy)-DECK
                L.box((0,yy,DECK+ht*.5),(40.,27.,ht+5),WHITE,L.pick(1.71,0,0))
                L.collider((0,yy,DECK+ht*.5),(41,27,ht))
            if not (i==1 and east):
                L.solid(-19,21,low,high,DECK,DECK+61,TILE if east else WHITE)
                pane(L,G,low+25,high-25,DECK+62,top,9 if i==1 else 3,True,east)
                if not east and i==1:
                    # Exposed mullions mark the full height of the old entrance.
                    for y in bay(low+25,high-25,9):
                        z=top(y)
                        L.box((29,y,.5*(DECK+z)),(55.,9.,z-DECK),WHITE,L.pick(1.04,0,0))
                if L.mid:
                    L.box((0,(low+high)*.5,DECK+62),(56,high-low,12),STEEL)
            else:
                L.box((0,330,729.),(57,high-low-45,43.),WHITE,L.pick(2.41,0,0))
                L.collider((0,330,729.),(56,high-low-45,43.))
                pane(L,G,low+25,high-25,748.,top,9,False,False)
                if L.mid:
                    L.box((0,330,703),(62,high-low-53,13.),DEEP)
                    L.box((0,330,695),(21,high-low-64,5.4),CANDLE)
                sign(L,(34,333,773),457,114,'bar',dual='bar')
            # Narrow spandrels above each opening take damage independently.
            L.collider((0,(high+low)*.5,min(h(low),h(high))-7),(34.,high-low,22.))

def sides(g):
    # Long banks of upper windows, split into two independently breakable
    # groups per side. The inland upper lounge overlooks the ticket hall.
    for s,k in [(-1,'S'),(1,'N')]:
        y=-890 if s<0 else 1550
        top=height(0,y,*WINGS[0 if s<0 else 2])
        for a,b,nm,parent in [(-1460,-610,'Rear','LandSouth' if s<0 else 'LandNorth'),
                              (-610,652,'Front','SideRoad' if s<0 else 'Mosaic')]:
            key='Loft'+nm+k
            L=g.piece(key,'Wall','Concrete',parent)
            glazing=not (s>0 and nm=='Front')
            if glazing:G=g.piece('Pane'+key,'Pane','Glass',key)
            p=((a+b)*.5,y,0);w=b-a
            with L.at(p,angles=(0,0,90*s)):
                if not glazing:
                    L.solid(-21,18,-w*.5,w*.5,DECK,top,WHITE)
                    if L.mid:
                        L.box((17.,0,DECK+117),(17,w,233),CYPRESS)
                        for j in bay(-w*.5+31,w*.5-31,L.pick(21,8,2)):
                            L.box((34,j,DECK+127),(44.,11.,254.),timber(L))
                        L.box((19.,0,DECK+274),(17.,w,33.),NAVY)
                        L.box((-27.,0,DECK+113),(12.,w,224.),TILE)
                    continue
                L.solid(-21,21,-w*.5,w*.5,DECK,481,WHITE)
                L.solid(-21,21,-w*.5,w*.5,827,top+14.,WHITE)
                for d in (-1,1):
                    L.solid(-23,22,(d*w*.5)-22,(d*w*.5)+22,480,828,CAST)
                with G.at(p,angles=(0,0,90*s)):
                    pane(L,G,-w*.5+19,w*.5-19,480,827,7 if w>1000 else 5,True,False)
                if L.mid:
                    L.box((3.,0,482.),(50.,w,11.),LEAD)
                    if s<0:
                        for xx in bay(-w*.5+53,w*.5-53,L.pick(15,9,4)):
                            L.box((36,xx,681.),(51.,8.,414.),timber(L),angles=(0,0,17.))

def envelope(g):
    vestibule(g,'Main',DOORS[0][0],180,438,'hall')
    lowbay(g,'LandSouth',(-1460,-389.5,0),180,1001,5,62,1)
    lowbay(g,'LandNorth',(-1460,1049.5,0),180,1001,5,62,1)
    vestibule(g,'GateA',DOORS[1][0],0,410,'gate1')
    vestibule(g,'GateB',DOORS[2][0],0,410,'gate2')
    lowbay(g,'QuaySouth',(890,-747.5,0),0,285,2)
    lowbay(g,'QuayCentre',(890,270,0),0,930,5,64)
    lowbay(g,'QuayNorth',(890,1347.5,0),0,405,2)
    vestibule(g,'SidePass',DOORS[3][0],90,332,'arrivals')
    lowbay(g,'Inland',(-1163,1550,0),90,594,3)
    mural(g)
    vestibule(g,'CarPass',DOORS[4][0],-90,370,'vehicles')
    lowbay(g,'SideCut',(-910,-890,0),-90,1100,5,97)
    lowbay(g,'SideRoad',(450,-890,0),-90,880,5,121)
    upperframe(g,'East');upperframe(g,'West')
    sides(g)
