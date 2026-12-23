"""Fuselage skin, torn shell cross sections, nose, gear fairings and cabin windows.
A single authored loft joins the short D-76 nose to the relief stretch stations.
"""
from mistral_core import *
FULL=(0,8,16,24,32,40,47,54,62,69,76,83,90,94,101,108,116,123,130,137,145,154,163,172,180)
LOW=(0,15,32,47,62,76,90,94,114,130,154,166,180)
STATIONS=(-720,-622,-510,-396,-282,-179,-91,-35,0,35,91,178,275,367,467,568,659,753,808,917,1056,1140)
JOINTS=(-720,-615,-314,-109,0,109,265,497,667,808,940,1056,1140)
PROFILE=((0,0,343),(20,110,343),(36,151,341),(48,176,319),
         (62,203,281),(90,204,186),(114,204,94),(130,190,54),
         (147,152,54),(165,77,54),(180,0,54))
PORTS=(135.,357.,581.)
def aa(a):return abs(a)
def radii(x):
    return plane.radii(max(-680.,x-U.x))
def fuse(x,a,pad=.0):
    w,b,t=radii(x)
    return V(x,(w+pad)*plane.sp(sind(a)),DECK+(t+b)*.5+((t-b)*.5+pad)*plane.sp(cosd(a)))
def contour(q,full):
    values=FULL if full else LOW
    return [s*q for s in S for q in values]if q is None else [x*q for x in values]
def bore(x,a):
    for (q,y,z),(t,v,w)in sections(PROFILE):
        if abs(a)<=t:
            k=(abs(a)-q)/(t-q)
            return V(x,copysign(mix(y,v,k),a),mix(z,w,k))
    return V(x,0.,54.)
def shell(x,a,pad=.0,g=None):
    v=fuse(x,a,pad)
    if not g:return v
    if abs(x)<98.1:
        f=sat(1.-abs(x)/98.)**1.5
        p=.373*radians(a)
        d=V(torn(a,g=='Nose'),sind(a)*(9.*sin(p*69.)+4.*sin(p*151.)),cosd(a)*17.*sin(p*91.))
        if abs(a)>129.9:
            d=V(d.x,d.y,d.z*sat((155.-abs(a))/20.))
        v+=f*d
    if x in DOOR and 62.<a<130.:
        w=1. if x==DOOR[0]else -1.
        t=(a-62.)/68.
        v+=V(10.*cos(t*35.)+8.*sin(t*16.)+2.7*w,8.*sin(t*17.)+4.,3.*sin(t*31.))*sin(t*pi)
    if x>=1090.:
        q=sat((x-1090.)/800.)
        d=V(-37.*q**6,53.*q*q,-79.*q*q)
        d+=V(2.,11.,4.)*(.46*cos(.058*v.y)+.41*sin(v.z*.117))*q**2
        v+=d
    return v
def outside(ps,radial):
    a,b,c,d=ps
    n=(c-a).cross(d-b).unit()
    if n.dot(radial)<0:n=-n
    return n if n.length()>.1 else V(radial).unit()
def radial(x,a):
    w,b,t=radii(x)
    return V(0.,copysign(abs(sind(a))**1.148,a),copysign(abs(cosd(a))**1.148,cosd(a))*2.*w/(t-b)).unit()
def skin_normal(x,a,g):
    dz=shell(x+.5,a,.0,g)-shell(x-.5,a,.0,g)
    du=shell(x,a+.06,.0,g)-shell(x,a-.06,.0,g)
    n=du.cross(dz).unit()
    return n if n.dot(radial(x,a))>0 else -n
def finish(x,a,ground):
    a=abs(a)
    if x>1743.:return CHIN*(.87 if x>1852. else .95)
    if x>1638. and a>28. and a<137.:return SAGE
    if 62.<a<90. and x<1560.:return WHITE0
    if 90.<=a<94. and x<1560.:return ORANGE
    if a>129.:return BELLY
    if a<24.:return GREY
    return SAGE
def outer(k,xs,g=None,beak=False):
    f=k.detail
    angles=FULL if f else LOW
    for s in S:
        rows=[[shell(x,a*s,.0,g)for a in angles]for x in xs]
        normals=[[skin_normal(x,a*s,g)for a in angles]for x in xs]
        for i,(l,r)in enumerate(sections(xs)):
            for j,(a,b)in enumerate(sections(angles)):
                if g=='Nose'and s>0 and l>=DOOR[0] and r<=DOOR[1] and a>=62 and b<=130:continue
                ring=(a+b)*.5
                q=(l+r)*.5
                m=finish(q,ring,g)
                if f:
                    if g and abs(q)<56. and random.random()<.54:m=random.choice((CHAR,ASH,SLAG))
                    if g and q>1710. and ring>112. and random.random()<.27:m=SLAG
                ps=rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]
                ns=normals[i][j],normals[i][j+1],normals[i+1][j+1],normals[i+1][j]
                if g and (abs(q)<92. or q>1835. or (s>0 and 746.<q<1110. and 62.<ring<130.)):
                    ns=outside(ps,radial(q,ring*s))
                # Continue the scale of rivets over multiple transverse rings.
                v0=([0,24,47,62,90,94,116,137,163,180]if f else [0,32,62,90,94,130,154,180])
                lo=max(t for t in v0 if t<=a);hi=min(t for t in v0 if t>=b)
                uv=((0,(a-lo)/(hi-lo)),(0,(b-lo)/(hi-lo)),(1,(b-lo)/(hi-lo)),(1,(a-lo)/(hi-lo)))
                face(ps,m,ns,uv,rnd(.957,1.04))
    if beak:
        last=[shell(xs[-1],a,.0,g)for a in tuple(angles)+tuple(-q for q in angles[-2:0:-1])]
        face(last,CHIN,X)
def band(k,g,x0,x1,a0,a1,s,key,m=PRINT):
    # The badges share the real, faceted section stations. A millimetric
    # stand-off keeps the wear and lettering on top through steep curvature.
    angles=FULL if k.detail else LOW
    xs=[x0]+[v for v in STATIONS if x0<v<x1]+[x1]
    aa=[a0]+[v for v in angles if a0<v<a1]+[a1]
    for l,r in sections(xs):
        for a,b in sections(aa):
            uv=[((x-x0)/(x1-x0)if s>0 else(x1-x)/(x1-x0),(t-a0)/(a1-a0))for x,t in ((l,a),(l,b),(r,b),(r,a))]
            ps=[shell(x,t*s,2.4,g)for x,t in ((l,a),(l,b),(r,b),(r,a))]
            face(ps,m.uv(key),outside(ps,Y*s),uv)
def external_details(k,g):
    f=k.detail
    both=g is None
    for s in S:
        if both or g=='Tail':
            band(k,g,-676.,-223.,62.,90.,s,'mline')
            if f:
                band(k,g,-632.,-580.,106.,114.,s,'mwarning',PRINT*.89)
                p=shell(-144.,s*79.,.0,g)
                with frame(p,X,-s*13.):
                    box((0.,s*1.,0.),(73.,8.,39.),FIR,1.2)
                    panel((0.,s*5.2,0.),X*65.,Z*31.,VENT,Y*s)
        if both or g=='Nose':
            band(k,g,173.,489.,62.,90.,s,'mcall')
            for x in PORTS:
                y=265.
                p=V(x,s*y,183.)
                if f:
                    cylinder(p-Y*s*4.,p+Y*s*4.,27.,FIR,16)
                    disk(p+Y*s*4.3,Y*s,21.5,GLAZE,17,ref=X*s)
                    torus(p+Y*s*4.53,Y,22.72,1.93,DARK0,16,5)
                    for a in range(0,360,45):stamp(p+Y*s*4.26+V(24.8*sind(a),0.,24.8*cosd(a)),Y*s,.91,SPAR,6)
                else:
                    disk(p+Y*s*4.3,Y*s,24.5,GLAZE,9,ref=X*s)
            if s<0 or both:
                if f:
                    outline=[(GATE+x,z+184.)for x,z in rounded(129.,222.,14.,3)]
                    edge=[]
                    for x,z in outline:
                        w,b,t=radii(x)
                        a=degrees(acos(max(-1.,min(1.,plane.sp((z-DECK-.5*(t+b))*2./(t-b),1./.852)))))
                        edge.append(shell(x,s*a,1.64,g))
                    pipe(edge,2.,DARK0,5,loop=True)
                    q=shell(GATE,94.*s,1.2,g)
                    handle(q-X*18.,q+X*14.,Y*s,4.7,1.72,ALU,6)
                    band(k,g,GATE-26.,GATE+26.,98.,106.,s,'mrescue')
                    band(k,g,GATE-43.,GATE+43.,69.,83.,s,'mdoor')
                else:
                    band(k,g,GATE-41.,GATE+41.,69.,83.,s,'mdoor')
            if f:
                band(k,g,697.,764.,73.,86.,s,'mweight')
                band(k,g,1060.,1117.,79.,89.,s,'mvalve')
    if f:
        for x in ((-703.,-169.)if g=='Tail'else (166.,750.,1089.)):
            if not g:continue
            pp=[shell(x,a,1.22,g)for a in range(-175,181,5)]
            pipe(pp,1.37,FIR,5,loop=True)
    for x,z,h in ((-522.,442.,52.),(931.,442.,51.),(1100.,434.,35.)):
        if not both and ((x<0.)!=(g=='Tail')):continue
        p=V(x,0.,z)
        path=[p+V(a,-3.,b)for a,b in ((-22.,-18.),(30.,-18.),(8.,h),(-11.,h))]
        prism(path,Y*6.,CHIN)
def walls(k,g):
    a,b=(.0,BULK)if g=='Nose'else(END,.0)
    blocks=[limits(a,b,-170.,170.,321.,437.)]
    for s in S:
        blocks.append(bound(((a+b)*.5,s*188.,342.),(b-a,74.,119.)))
        spanside=[(a,b)] if g!='Nose' or s<0 else [(a,DOOR[0]),(DOOR[1],b)]
        for l,r in spanside:
            blocks.append(bound(((l+r)*.5,230.*s,159.),(r-l,63.,281.)))
    k.piece(g+'Shell',blocks)
    outer(k,[x for x in (STATIONS if k.detail else JOINTS)if a<=x<=b],g)
    external_details(k,g)
    arches(k,g)
    if g=='Nose':escape(k)
def arches(k,g):
    f=k.detail
    fore=g=='Nose'
    forward=-1. if fore else 1.
    n=X*forward
    aa=FULL if f else LOW
    # Fuselage ring failure. Wrinkled backing, a torn seam of shiny skin
    # flanges, darkened stringers and sheaves of wires bridge the exposed edge.
    for s in S:
        for a,b in sections(aa):
            pa=shell(.0,s*a,.0,g);pb=shell(.0,s*b,.0,g)
            qa=bore(.0,s*a);qb=bore(.0,s*b)
            if a>=147:continue
            if (pa-qa).length()<2. and (pb-qb).length()<2.:continue
            ps=[pa,pb,qb,qa]
            face(ps,random.choice((CHAR,STRUT,DROSS,SLAG)),outside(ps,n),UV)
            if f:
                edgea=mix(pa,qa,.147)+n*7.
                edgeb=mix(pb,qb,.147)+n*7.
                sheetpair([pa,pb,edgeb,edgea],random.choice((ASH,SPAR,WARM,ALU)),other=STRUT)
                if a<137. and (a%3!=1 or a in (62.,90.,94.)):
                    p=mix(pa,qa,rnd(.24,.76));q=mix(pb,qb,rnd(.24,.76))
                    d=p+n*rnd(18.,66.)+Y*s*rnd(-5.,7.)-Z*rnd(-2.,14.)
                    if p.z<74.:d=V(d.x,d.y,max(15.,d.z))
                    bar(p-n*19.,d,rnd(2.4,6.1),rnd(3.1,7.3),random.choice((CAST,SPAR,LEAD,WARM)))
                    if a%2==0:
                        spike(p,q,d+Z*rnd(2.,24.),random.choice((SLAG,ASH,SAGE,WARM)))
                    if a%4==0:
                        disk((p+q)*.5+n*8.,n,5.8,INK,7)
            elif a<138 and a%3==0:
                spike(pa,pb,mix(pa,pb,.67)+n*43.,ASH)
        q=[bore(.0,s*t)for t in (0.,20.,36.,48.,62.,90.,114.,130.)]
        for p,r in sections(q):bar(p,r,6.4,6.9,CAST)
        if not f:continue
        for a in ((-29.,-78.,-119.)if s<0 else (46.,70.,122.)):
            if not fore and a in (70.,-119.):continue
            p=mix(shell(.0,a,.0,g),bore(.0,a),.56)
            d=min(rnd(56.,131.),p.z-21.)
            if abs(a)<49.:d=min(d,p.z-262.)
            d=max(d,14.)
            count=random.randint(2,4)
            for i in range(count):
                u=Y*s*(i-1)*3.1
                path=[p+u-n*24.,p+u+n*7.,p+u+n*23.-Z*4.,
                      p+u+n*rnd(21.,45.)-Z*d*.51+Y*s*rnd(2.,12.),
                      p+u+n*rnd(12.,37.)-Z*d+Y*s*rnd(2.,18.)]
                pipe(path,1.32 if i else 2.45,(RUBBER0,SLAG,RUBBER0,RED0)[i],6)
                if i:
                    t=path[-1]
                    cylinder(t,t-Z*rnd(2.,6.),.72,BRASS,5)
        for a in (52.,90.,116.):
            p=shell(.0,a*s,.0,g)
            q=shell(.0,(a+13.)*s,.0,g)
            t=p+n*rnd(39.,63.)+Y*s*26.
            r=q+n*rnd(11.,52.)+Y*s*13.
            sheetpair([p,q,r,t],SAGE,other=ASH)
            bar(p,t,3.,2.8,CUT)
def escape(k):
    # A cargo access panel and its sponson are gone. The bent liner slopes
    # out to the meadow while a clear 213 cm headspace remains below the lip.
    f=k.detail
    aa=FULL if f else LOW
    l,r=DOOR
    for end,sign in ((l,1.),(r,-1.)):
        sub=[a for a in aa if 62.<=a<=130.]
        for a,b in sections(sub):
            p=shell(end,a,.0,'Nose');q=shell(end,b,.0,'Nose')
            t=bore(end,a);u=bore(end,b)
            ps=[p,q,u,t]
            face(ps,random.choice((STRUT,ASH,DROSS)),outside(ps,X*sign),UV)
            if f:
                e=mix(p,t,.28)+X*sign*7.9;h=mix(q,u,.28)+X*sign*5.1
                sheetpair([p,q,h,e],random.choice((ALU,SPAR,WARM)))
                if a%2==0:
                    d=p+X*sign*rnd(7.,23.)+Y*rnd(9.,31.)
                    spike(p,q,d,random.choice((SLAG,ASH,SPAR)))
                    bar(p,d,2.45,3.8,CAST)
        bar((end,199.,52.),(end,201.,281.),8.3,14.4,CAST)
    p=shell(l,62.,.0,'Nose');q=shell(r,62.,.0,'Nose')
    face([p,q,bore(r,62.),bore(l,62.)],STRUT,-Z,UV)
    bar(bore(l,62.),bore(r,62.),13.,11.,SPAR)
    bar(p,q,7.,7.,STRUT)
    if f:
        k.lamp((GATE,171.,266.),166.)
        panel((GATE,193.9,279.),-X*94.,Z*18.,STRIPE,-Y)
        box((GATE,195.,301.),(91.,11.,36.),DARK0,1.33)
        notice((GATE,189.3,301.),-Y,66.,32.,'mexit',PRINT.m(glow=.86))
        box((GATE,206.,270.),(38.,11.,9.),CAUTION,1.1)
        for i in range(4):
            path=[V(l-15.,232.+i*2.7,287.),V(l+3.,234.+i*2.,281.),
                  V(l+12.+i*3.,234.+i*2.,261.),V(l+11.+i*2.,238.+i*3.,rnd(186.,231.))]
            pipe(path,1.8 if i==0 else .91,RUBBER0 if i%2==0 else RED0,5)
        p=V(r-3.,230.,103.)
        bar(p,p+V(41.,93.,-96.),9.3,9.3,STRUT)
        sheetpair([p,p+Z*59.,p+V(54.,84.,46.),p+V(43.,93.,-96.)],SLAG,other=ASH)
def cockpit(k,g):
    f=k.detail
    control=[(0,1192,1331),(14,1182,1322),(27,1164,1305),(39,1125,1277),
             (50,1069,1238),(59,1028,1194),(67,993,1147),(74,987,1076)]
    for s in S:
        width=5 if f else 3
        rows=[]
        for a,x0,x1 in control:
            rows.append([shell(mix(x0,x1,v/(width-1))+360.,s*a,5.6 if f else 8.6,g) for v in range(width)])
        for i in range(len(rows)-1):
            for j in range(width-1):
                a,b,c,d=rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]
                ps=[a,b,c,d]
                n=outside(ps,X+Y*s*.61+Z*.5)
                m=GLAZE
                if g and s>0 and i in (0,1,2,3):m=CRACK if j%3 else INK
                face(ps,m,n,((.0,j/(width-1)),(1.,j/(width-1)),(1.,(j+1)/(width-1)),(.0,(j+1)/(width-1))))
                if f and g and s>0 and i in (1,2)and j in (1,2,3):
                    t=.37*a+.63*c+n*3.
                    spike(a,b,t+7.*n,GLAZE)
                    bar(t,c+n*3.1,1.32,1.17,SPAR)
        for j in (0,width-1):pipe([row[j]for row in rows],3.7,CHIN,6 if f else 4)
        for i in (0,2,4,6,7):
            if i or s>0:pipe(rows[i],3.8,CHIN,6 if f else 4)
        if f:
            for i in (1,3):
                a=rows[i][4];b=rows[i-1][1]
                pipe([a+Z*5.,mix(a,b,.36)+Z*8.,b+Z*5.],1.3,INK,5)
            for i in (0,2,4):
                round_light(rows[i][4]+V(3.,3.*s,4.),V(.7,.3*s,.65),3.7,DARK0,STRUT,7)
            for a,x0,length in ((108.,1618.,74.),(121.,1584.,65.)):
                p=shell(x0,a*s,.0,g)
                q=p+X*length+Y*12.*s-Z*(27. if s<0 else 6.)
                cylinder(p,q,2.91,CAST,8,r2=1.7)
            p=shell(1298.,105.*s,1.2,g)
            bar(p-X*36.,p+X*27.,9.,6.4,CHIN)
            band(k,g,1171.,1284.,79.,90.,s,'mnumber')
            band(k,g,1189.,1266.,98.,106.,s,'mserial')
        else:
            band(k,g,1171.,1284.,76.,90.,s,'mnumber')
def beak(k,g=None):
    f=k.detail
    if g:
        k.piece('NoseCab',[
            limits(1128.,1390.,-224.,224.,26.,410.),
            limits(1390.,1570.,-201.,201.,28.,353.),
            limits(1570.,1736.,-128.,163.,38.,260.),
            limits(1736.,1847.,-51.,115.,39.,152.)])
    xs=[BULK]+[x+360 for x,*_ in plane.POINTS if x>780.]
    if not f:xs=[BULK,1288,1453,1584,1696,1794,1840,1890]
    outer(k,xs,g,True)
    cockpit(k,g)
    if not g:
        for s in S:
            with frame((1248.,36.*s,-1.),Y,-7.3):
                box(O,(246.,71.,13.),BELLY)
        return
    k.skid((1147.,-48.,1.),107.)
    k.heat((1448.,-152.,176.),67.)
    p=V(1138.,.0,197.)
    panel(p,-Y*418.,Z*302.,GREY,-X)
    if not f:
        box((1132.,.0,157.),(11.,138.,202.),DARK0)
        return
    # Cockpit access bulkhead. Mechanical panel, jump light and strapped bottles.
    for s in S:
        box((1130.,151.*s,198.),(12.,88.,276.),FIR,2.7)
        for z in (109.,211.):
            box((1124.,145.*s,z),(7.7,67.,84.),DARK0,1.4)
            panel((1119.86,145.*s,z),-Y*59.,Z*75.,VENT,-X)
        notice((1123.7,146.*s,277.),-X,41.,31.,'mdanger'if s>0 else 'mvalve')
        box((1126.,88.*s,190.),(16.,13.,269.),CAST,1.9)
        for z in (98.,178.,246.):
            cylinder((1123.,88.*s,z),(1116.,88.*s,z),4.,BRIGHT,6)
    box((1130.,.0,164.),(16.,156.,222.),CHIN,4.)
    box((1122.,.0,165.),(8.,137.,207.),EQUIP,3.)
    rounded_edge=[V(1117.,u,z+165.)for u,z in rounded(125.,199.,12.,2)]
    pipe(rounded_edge,1.61,STRUT,6,loop=True)
    for q in (35.,85.,117.,167.):box((1116.,51.,q+53.),(8.,17.,5.),CAST,.76)
    notice((1117.2,.0,238.),-X,52.,34.,'mnotice')
    box((1115.,.0,196.),(6.,81.,48.),INK,1.04)
    notice((1111.7,.0,196.),-X,78.,45.,'mflight',PRINT.m(glow=.32))
    panel((1116.,.0,86.),-Y*89.,Z*14.,STRIPE,-X)
    box((1115.,-41.,151.),(9.,16.,31.),CAST,1.)
    handle((1112.,-41.,139.),(1112.,-41.,162.),-X,8.8,2.1,ALU)
    box((1123.,.0,289.),(21.,156.,18.),DARK0,2.)
    panel((1112.,.0,289.),-Y*128.,Z*13.,CHEVRON,-X)
    box((1121.,.0,309.),(19.,48.,16.),FIR,1.6)
    box((1110.,.0,309.),(6.,37.,9.),BEACON,1.3)
    for s in S:
        path=[V(1118.,148.*s,77.),V(1112.,178.*s,71.),V(1106.,188.*s,83.),
              V(1107.,186.*s,234.),V(1107.,169.*s,291.),V(1117.,59.*s,305.)]
        pipe(path,3.6,RUBBER0,7)
        pipe(shift(path,X,7.),2.3,RED0,6)
    k.lamp((1041.,.0,269.),242.)

def sponson(k,s,g=None):
    f=k.detail
    front=g=='Nose'
    role='Forward'if front else 'Aft'
    # Sponsons enclose the landing wheel wells and sit below the main
    # pressure shell. The dropped cargo door tears away the right fairing.
    shape=[(-807.,207.,111.,15.,32.),(-714.,214.,91.,41.,59.),
           (-582.,229.,86.,64.,93.),(-411.,236.,77.,81.,113.),
           (-176.,242.,79.,86.,115.),(-64.,244.,81.,84.,116.),(.0,244.,81.,84.,116.),
           (64.,244.,81.,84.,116.),(318.,244.,81.,84.,116.),(532.,244.,81.,84.,116.),
           (664.,235.,87.,79.,107.),(759.,232.,91.,68.,88.),(893.,228.,104.,48.,76.),
           (1028.,210.,121.,28.,33.),(1087.,207.,139.,12.,16.)]
    if g:
        if front:shape=[p for p in shape if p[0]>=.0 and (s<0 or p[0]<DOOR[0])]
        else:shape=[p for p in shape if p[0]<=.0]
        if front:
            blocks=[bound((339.,278.*s,84.),(678.,96.,184.))]
            if s<0:blocks.append(bound((829.,258.*s,91.),(302.,74.,148.)))
            else:blocks.append(bound((717.,258.*s,101.),(78.,71.,157.)))
        else:
            blocks=[bound((-225.,272.*s,78.),(450.,105.,182.)),
                    bound((-541.,255.*s,83.),(194.,85.,174.))]
        k.piece(oriented(g+'Gear',s),blocks)
        k.skid(((334. if front else -310.),246.*s,1.),71.)
    elif not f:shape=[shape[i]for i in (0,2,3,6,9,11,13,14)]
    n=21 if f else 10
    rows=[]
    for x,y,z,ry,rz in shape:
        row=[]
        for i in range(n):
            t=tau*i/n
            p=V(x,s*max(210.,y+ry*plane.sp(cos(t),.67)),z+rz*plane.sp(sin(t),.75))
            if g:
                a=sin(t*3.)+cos(t*7.)
                rear=sat(1.-abs(x)/166.)
                d=V(16.*a+5.*sin(t*9.),8.*s*cos(t*4.),6.*sin(t*5.))*rear
                if s>0 and front:d+=V(21.*a,7.*sin(t*4.),4.*a)*sat((x-660.)/91.)
                p+=d
                p=V(p.x,s*max(abs(p.y),208.),max(-18.-3.*sin(x*.054),p.z))
            row.append(p)
        rows.append(row)
    def finishrow(i,j):
        if g and abs(shape[i][0])<64. and (i+j)%3==1:return SLAG
        if n*.49<j<n*.95:return CHIN
        return GREY*rnd(.963,1.04)
    skin(rows,finishrow,True,True,False)
    for row,h in ((rows[0],-1),(rows[-1],1)):face(row,SLAG if g else CHIN,X*h)
    if f:
        for x,y in (((149.,328.),(377.,328.),(583.,321.))if front else ((-148.,328.),(-356.,321.))):
            p=V(x,y*s,87.)
            if x>550.:p+=Y*s*2.7
            with frame(p,Z,(-4. if x>550. else 2. if x<-300. else .0)*s):
                box((.0,-s*1.6,.0),(111.,9.,43.),FIR,1.84)
                panel((.0,3.21*s,.0),X*98.,Z*31.,VENT,Y*s)
                for dx in S:box((51.*dx,3.8*s,.0),(4.,3.,41.),LEAD)
                for dx in (-21.,21.):box((dx,3.9*s,.0),(3.,3.,34.),LEAD)
                for dx in S:
                    a=V(dx*41.,s*1.6,33.)
                    box(a,(12.,4.,11.),DARK0,.9)
                    stamp(a+Y*s*2.21,Y*s,2.4,SPAR,6)
            if abs(x)<170.:notice((x,328.*s,132.),Y*s,41.,27.,'mstep')
        p=V((697. if front else -532.),(301. if front else 302.)*s,96.)
        cylinder(p-Y*s*14.,p+Y*s*8.,18.6,FIR,14)
        disk(p+Y*s*8.4,Y*s,14.7,GLAZE,17,ref=X*s)
        torus(p+Y*s*8.6,Y,16.,1.4,LEAD,13,5)
        for i in range(7):
            x=random.choice((-1,1))*rnd(17.,62.)
            p=V(x,rnd(264.,322.)*s,rnd(63.,139.))
            q=p+V(rnd(-34.,34.),s*rnd(18.,61.),rnd(-42.,14.))
            bar(p,q,rnd(2.,6.),5.1,random.choice((SPAR,CAST,STRUT)))
            spike(p,q,p+Z*19.,SLAG)
        if front and s>0:
            for i in range(5):
                p=V(744.,s*(253.+i*8.),rng:=rnd(72.,153.))
                path=[p,p+V(31.,3.,-4.),p+V(rnd(22.,64.),13.,-24.),
                      p+V(rnd(38.,62.),rnd(7.,23.),-rng+3.)]
                pipe(path,rnd(1.,2.8),RUBBER0 if i%2 else DROSS,5)
            p=V(682.,306.,28.)
            q=p+V(109.,57.,-36.)
            spike(p,q,p+Z*76.,SAGE)
            bar(p+Z*69.,q,4.7,3.6,STRUT)
def fuselage(k):
    if k.group:
        g=k.group
        walls(k,g)
        for s in S:sponson(k,s,g)
        if g=='Nose':beak(k,g)
    else:
        outer(k,[-720.,-421.,-92.,264.,568.,808.,1056.,1140.])
        external_details(k,None)
        for s in S:sponson(k,s)
        beak(k)
