"""Building shells, shop windows and their contents. +X looks out to the road."""
from shop import *
class Reveal(Panel):
    def seam(self,y,z,flip=False,mat=BLOCK,nx=1):
        super().seam(y,z,flip,mat,nx)
# Half width, sill, head, rise, number of lights, shutter or open counter.
BAYS={
'Forno':[(111,63,193,41,3,'glazed'),(82,0,222,21,0,'door'),(121,54,190,39,3,'glazed'),(114,63,190,39,3,'glazed')],
'Cesta':[(124,62,219,0,2,'open'),(84,0,231,0,0,'door'),(132,49,225,0,3,'glazed'),(120,74,225,0,2,'glazed')],
'Cala':[(103,86,181,48,3,'glazed'),(83,0,220,18,0,'door'),(132,70,211,0,2,'open'),(133,76,211,0,2,'glazed')],
'Berto':[(126,57,224,0,2,'glazed'),(86,0,228,0,0,'door'),(124,76,228,0,3,'glazed'),(135,15,228,0,3,'shutter')],
'Levante':[(117,49,214,21,4,'glazed'),(81,0,221,24,0,'door'),(127,41,208,19,4,'glazed'),(127,41,208,19,4,'glazed')],
'Sole':[(119,72,177,57,2,'glazed'),(85,0,219,29,0,'door'),(126,65,194,41,3,'glazed'),(122,83,194,41,2,'open')]}
def styles(L):
    k=L.key
    case,inner,lower={
      'Forno':(wood(L,.68),fade(WALL,.95),BLOCK),
      'Cesta':(L.primary,WALL,LIME),
      'Cala':(NAVY,paint('b9dbe0',.41,.03,.24,'ceramic'),L.secondary),
      'Berto':(LEAD,fade(WALL,.8),TARNISH),
      'Levante':(wood(L,.49),paint('edd7b8',.7,.02,.4,'plaster'),L.primary),
      'Sole':(L.secondary,WALL,paint('96c9b8',.43,.04,.26,'ceramic'))}[k]
    return case,inner,lower
def cove(L,i,head,rise,r,sill,case):
    # Jambs and curved headers form a deep reveal ahead of the reflective face.
    if L.mid:
        a=np.linspace(0,pi,L.pick(17,9,4) if rise else 2)
        curve=xyz(1,r*np.cos(a),head+rise*np.sin(a))
        L.stripbox(curve,-Z*6.4,X*9.,case)
    for s in (-1,1):
        L.box((1,s*(r-3.),(sill+head)*.5),(16.,7.,head-sill),case)
        if L.hi:
            L.box((6.41,s*(r+4.),(sill+head)*.5),(17.,6.,head-sill-1),fade(case,1.21))
            L.box((-12.,s*(r+4.),(sill+head)*.5),(7.,13.,head-sill),fade(case,.86))
    if sill>0:
        L.box((.58,0,sill),(36.,r*2+16,8.4),fade(BLOCK,.94),L.pick(1.13,0,0))
        L.box((3.,0,sill+6.6),(18.1,r*2,6.1),case)
    else:
        L.box((2.,0,1.31),(33.,r*2,2.38),STONE)
        if L.hi:
            L.box((16.,0,3.),(6.1,r*2-7,1.4),BRASS)

def glazed(L,G,i,r,sill,head,rise,n,mode,case):
    low=sill+6.
    def top(y):return head+rise*np.sqrt(np.maximum(0.,1.-(v(y)/r)**2))
    cap=top(0.)
    # Each window is a separate shatterable piece. Keep the exposed wooden or
    # steel sash in the frame. The inner face has a visible pair of safety lines.
    G.collider((-.4,0,.5*(low+head)),(5.2,2*r,head-low))
    if rise:G.collider((-.4,0,head+rise*.386),(5.2,1.64*r,rise*.77))
    origin=G.r.uniform(.03,.31)
    light=GLASS.tint([.86,.75,1.01,.76,.83,1.06][L.shop.index]*G.pick(1.,.97,.78))
    for j in range(n):
        lo,hi=-r+2*r*j/n,-r+2*r*(j+1)/n
        q=np.linspace(lo,hi,G.pick(6,3,2) if rise else 2)
        u=origin+.547*(.5-q/(2*r))
        uv=np.stack([xyz(u,0,0)[...,:2],xyz(u,1,0)[...,:2]])
        G.grid([xyz(-.76,q,top(q)),xyz(-.76,q,low)],fade(light,.933+.089*(j%2)),
               N=np.tile(X,(2,len(q),1)),uv=uv)
        if j>0 and L.mid:
            L.box((-.36,lo,.5*(low+top(lo))),(10.,5.46,top(lo)-low),case)
            if L.hi:L.box((4.5,lo,.5*(low+top(lo))),(2.47,2.3,top(lo)-low-1.11),L.trim)
        elif j>0:
            L.skin((4.1,lo,.5*(low+top(lo))),7.,top(lo)-low,case)
    if L.far:L.skin((4.2,0.,head-18.),r*2,8.,case)
    if L.mid:
        h=head-27 if not rise else head-5
        L.box((0.,0,h),(13.,r*2,7.),case)
        if L.hi:
            L.box((5.1,0,h+4.1),(8.,r*2,2.),fade(case,1.26))
            for y in spread(-r+11.,r-11.,n*2):
                z=top(y)
                if z>h+3:L.box((-.5,y,.5*(z+h)),(6.,3.16,z-h),case)
        # Printed foil stripe and ceramic decal are taken out with the glass.
        if L.key not in ('Berto','Levante'):
            for s in (-1,1):
                for z in [sill+33,sill+40]:
                    G.skin((-.76+s*.35,0,z),2*r-1,2.61 if z==sill+33 else 1.16,L.trim,X*s)
        elif L.hi and L.key=='Berto':
            # Small welded diamond grilles installed inside the shop.
            w=2*r-5
            z0=low+3;z1=h-1
            for sign in (-1,1):
                for a in range(-218,int(w)+1,37):
                    t0=max(0,-a);t1=min(z1-z0,w-a)
                    if t1-t0<3:continue
                    p0=(-8.,sign*(a+t0-w*.5),z0+t0);p1=(-8.,sign*(a+t1-w*.5),z0+t1)
                    G.beam(p0,p1,1.58,1.31,LEAD)
        if i in (0,3):
            y=(r-r/n)*(1 if i==0 else -1)
            z=(low+h)*.5+11.
            radius=min(27.,r/n*.73)
            for s in (-1,1):
                G.disc((-.76+s*.61,y,z),radius,printed(L.key+'Seal'),X*s,G.pick(24,12,6))
            if G.hi:
                for s in (-1,1):G.disc((-.76+s*.72,y,z),radius*.87,printed(L.key+'Icon'),X*s,23)
        if i==2 and L.hi:
            notices=[(-r*.706,124,31,42,L.key+'Poster',-4),(-r*.64,92,23,18,'mail',5)]
            if L.key=='Levante':
                notices.extend([(r*.27,102,38,51,'news',2),(r*.74,133,34,43,'daily',-5)])
            for j,(y,z,w,h,key,a) in enumerate(notices):
                G.leaflet((-.25+.053*j,y,z),w,h,key,a,pins=True)
                with G.at((-1.4-.047*j,y,z),angles=(a,0,0)):
                    G.skin(O,w,h,printed('daily' if key=='news' else 'news') if key in ['news','daily'] else PAPER,-X)
    if L.key in ('Berto','Cesta') and L.mid and i==0:
        L.box((10,0,head-16),(14,2*r+11,41),ROLLER)
        L.box((11,0,head-38),(16.,2*r+11,6.),LEAD)
def opening(L,i,r,sill,head,case):
    if L.key=='Cesta':
        for s in [-1,1]:
            for j in range(2 if L.hi else 1):
                with L.at((13+14*j,s*(r+19),sill+(head-sill)*.5),angles=(0,0,23*s)):
                    L.box((8.,0,0),(12.,44.,head-sill),fade(case,.87))
                    if L.hi:
                        for z in np.arange(-(head-sill)*.5+14.,(head-sill)*.5-2.,12.1):
                            L.box((13.,0,z),(7.7,36.,10.7),case,angles=(0,-23,0))
    if L.mid:
        L.box((6.,0,head-14.),(14.,r*2,31.),ROLLER)
        L.box((7.,0,head-32.),(19.,r*2,5.),case)
    L.box((6.,0,sill+4.),(87.,r*2+11.,8.4),STONE,L.pick(2.07,0,0))
    L.hit(-32.,47.,-r,r,sill-3,sill+8.)
    if L.hi:
        for s in (-1,1):L.beam((17,s*r*.67,sill-34),(47,s*r*.67,sill),4.4,6.1,case)
def blind(L,G,i,r,sill,head,case):
    h=head-sill-5
    G.fixed((2.,0,sill+h*.5),(11.,r*2,h),ROLLER)
    G.box((6,0,sill+4.),(15.,r*2,9.),LEAD)
    if G.mid:
        G.sign((11.,0,124.),133.,35.,motto(L),fill=L.secondary,edge=3)
        if G.hi:
            for z in np.arange(sill+16.,head-1,11.):
                G.box((7.3,0,z),(2.16,r*2,2.4),ALLOY)
            G.leaflet((9.,68.,73.),29.,46.,'BertoPoster',3,pins=True)
            G.leaflet((9.,31.,71.),18.,31.,'mail',-6,pins=True)
            G.box((11.,0,sill+29.),(9.1,24.,5.),DARK)
    L.box((12.,0,head-1),(21.,r*2,16.),case)
def entrance(L,r,head,case):
    # A double leaf timber door folds inward against the jambs. Blade handles,
    # brass kick plates and metal hinges remain visible to the entering player.
    for sign in (-1,1):
        y=sign*(r-3)
        L.collider((-51.,y,109.),(84.,7.,218.))
        if L.far:
            L.box((-51.,y,39.),(83.,8.,68.),case)
            L.box((-51.,y,103.),(83.,8.,6.1),case)
            L.box((-89.,y,109.),(7.,8.,209.),case)
        if L.mid:
            with L.at((-51.,y,109.),angles=(0,0,3.*sign)):
                L.box((0.,0.,-73.),(83.,8.,68.),case,L.pick(1.4,0,0))
                L.box((0.,0.,99.),(82.,9.,14.),case)
                for s in (-1,1):
                    L.box((s*37.,0.,8.),(8.,8.,194.),case)
                    if L.hi:
                        L.box((0.,s*4.,-87.),(77.,2.,17.),BRASS)
                        L.box((0.,s*3.8,-51.),(69.,2.,12.),fade(case,1.18))
                L.box((0.,0.,16.),(82.,7.,8.1),case)
                L.skin((0.,2*sign,31.),71.,124.,fade(GLASS,.71),Y*sign)
                if L.hi:
                    L.pipe([(-28,0,-13),(-28,-9*sign,-13),(-28,-9*sign,24),(-28,0,24)],2.14,BRASS,8)
                    for z in [-93.,74.]:L.bar((40,0,z),(40,0,z+17),2.71,STEEL,True)
    if L.mid:
        L.box((0.,0.,218.),(17.,r*2-2.,9.),case)
        L.box((0.,0.,head+5.),(11.,r*2-3.,max(13,2*(head-214))),ROLLER)
        L.box((14.,r+38,154.),(6.,36.,41.),BRASS,L.pick(1.14,0,0))
        L.skin((17.39,r+38,154.),32.,37.,'hours')
        L.box((16.,-r-27,161.),(11.,23.,31.),case,L.pick(1.92,0,0))
        L.disc((22.,-r-27,161.),9.84,printed(L.key+'Icon'),X,L.pick(14,8,5))
        if L.hi:
            L.skin((19.,r+38,118.),19.,25.,'mail')
            for j in (-1,1):L.box((23.,-r-27,161.+j*11.87),(3.1,16.,1.4),ALLOY)
            L.pin((23.,-r-27,143.),1.8,1.29,SCREEN,X,9)
            # Backed rubber threshold mat.
            L.box((-49.,0,1.4),(62.,129.,1.51),RUBBER,.41)
            for j in range(-5,6):L.box((-49.,j*10.8,2.2),(59.,1.79,.31),MID)
    if L.hi:
        # Rounded canopy lamp underneath the balcony, between both brackets.
        L.box((21.,0,277.),(16.,71.,19.),LEAD,1.77)
        L.box((28.,0,274.),(12.,61.,11.),LIGHT,2.87)
        for j in range(-3,4):L.box((34.,j*8.6,275.),(3.,1.07,16.),LEAD)
        L.box((24.,0,244.),(15.,125.,21.),L.primary)
        L.skin((31.79,0,244.),121.,16.,motto(L))

def facade(g):
    for i,base in enumerate(BASES):
        r,sill,head,rise,n,mode=BAYS[g.key][i]
        suffix='ABCD'[i]
        L=g.piece('Bay'+suffix,'Wall','Concrete',front=True)
        case,inner,lower=styles(L)
        with L.at((0,base,0)):
            face=L.base
            if g.key=='Berto':face=fade(BLOCK,.76)
            if g.key=='Cala':face=fade(LIME,.95)
            if g.key=='Levante':face=fade(WALL,.92)
            if g.key=='Sole':face=paint('eed7b8',.6,.02,.34,'plaster')
            with L.at((13.,0,0)):
                shell=Reveal(L,340.,0.,315.,26.,face,inner,seed=i+g.index*13)
                shell.build(r,sill,head,rise)
                if rise:
                    trim=L.trim if g.key=='Levante' else BLOCK if g.key=='Forno' else L.secondary
                    shell.molding(r,head,rise,10.,7.5,trim,seg=L.pick(15,9,5),keystone=g.key in ('Forno','Levante'),sill=sill,foot=L.mid)
            # Plinth, interior skirting and weathering at the street line.
            if i==1:
                for s in [-1,1]:
                    L.box((14.,s*(r+170)*.5,19.),(6.,170-r,38.),lower)
            else:
                h=min(37.,sill*.92)
                L.box((14.,0,h*.5),(7.,340.,h),lower)
                L.box((-13.,0,5.),(4.,340.,10.),fade(case,.83))
                if L.mid and sill>41.:
                    for m in (-1.,1.):L.box((16.,m*139.,.5*sill),(8.,16.,sill),lower)
            if L.mid:
                L.box((13.,0,305.),(8.,339.96,19.5),fade(BLOCK,1.03))
                if L.hi:L.box((16.,0,295.),(11.,339.87,4.),fade(case,1.14))
            cove(L,i,head,rise,r,sill,case)
            if i==1:entrance(L,r,head,case)
            elif mode=='open':opening(L,i,r,sill,head,case)
            else:
                G=g.piece(('Pane' if mode=='glazed' else 'Blind')+suffix,
                          'Pane' if mode=='glazed' else 'Fittings','Glass' if mode=='glazed' else 'Steel','Bay'+suffix,True)
                with G.at((0.,base,0.)):
                    if mode=='glazed':glazed(L,G,i,r,sill,head,rise,n,mode,case)
                    else:blind(L,G,i,r,sill,head,case)
            if L.mid and i!=1:
                for j in [-1,1]:
                    L.box((15.,j*(r+11),.5*(sill+head)),(9.,10.,head-sill+1),case)
                    if L.hi:L.box((19.,j*(r+11),.5*(sill+head)),(4.7,5.7,head-sill-8),L.trim)
                if g.key=='Levante':
                    for d in (-1,1):
                        L.box((19.,d*154.,142.),(14.,23.,284.),L.primary,L.pick(1.7,0,0))
                        if L.hi:
                            L.box((24.,d*154.,118.),(8.,9.2,219.),L.trim)
                            L.box((21.,d*154.,235.),(17.,28.,21.),L.primary,1.18)
    g.light('BayB',(82.,-170.,246.),271.,True)
