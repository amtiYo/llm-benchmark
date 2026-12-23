"""Airfoil sections, flying surfaces, gear fairings and suspended stores."""
from wing_core import *

# Span station, leading edge, trailing edge and half-thickness. Chords are
# along body X and local span follows the four-degree dihedral.
MAIN=[
    (-34.,142.,-152.,20.2),(.0,132.,-144.,19.8),(33.,123.,-132.,18.7),
    (61.,116.,-127.,18.1),(109.,109.,-123.,17.3),(176.,101.,-117.,15.4),
    (222.,96.,-111.,14.1),(259.,91.,-106.,13.4),(302.,86.,-102.,12.7),
    (361.,79.,-97.,11.1),(434.,71.,-90.,9.2),(476.,65.,-86.,8.5),
    (496.,61.,-83.,7.8),(508.,56.,-81.,6.8),(515.,49.,-72.,5.3),
    (519.,39.,-61.,4.1),(520.,31.,-51.,3.1)]
STAB=[(7.,-367.,-578.,10.),(22.,-383.,-579.,9.96),(66.,-406.,-575.,8.7),
      (133.,-441.,-565.,7.1),(184.,-465.,-553.,5.07),(192.,-469.,-549.,4.64),
      (197.,-475.,-541.,3.4),(199.,-481.,-536.,2.83)]
VERT=[(154.,-257.,-588.,17.6),(171.,-282.,-603.,16.8),(186.,-307.,-615.,15.3),
      (202.,-341.,-620.,14.),(229.,-390.,-618.,11.3),(254.,-411.,-613.,10.4),
      (286.,-428.,-606.,9.),(326.,-451.,-598.,7.62),(366.,-472.,-588.,6.48),
      (387.,-483.,-582.,5.84),(393.,-488.,-579.,5.16),(396.,-495.,-571.,3.9)]
GUN=paint('555e5e',.47,.38,0.,.86,'grit')
TIP=paint('414b51',.44,.36,0.,.69)
PODTOP=paint('7c856c',.6,.19,0.,.91,'grit')
PODDARK=paint('4c5349',.64,.27,0.,.87,'grit')

def foil(profile,u,t,side,offset=.0):
    a,b,w=at(profile,u)
    t=sat(t)
    h=w*(2.84*sqrt(t)*(1.-t)*(1.-.24*t)+.042)
    bow=w*sin(pi*t)*(.12 if profile is MAIN else .0)
    x=mix(a,b,t)
    if profile is VERT:return V(x,side*(h+offset),u)
    if profile is STAB:return V(x,u,190.+side*(h+offset))
    return V(x,u,bow+side*(h+offset))
def at_x(profile,u,x,side=1,offset=.0):
    a,b,_=at(profile,u)
    return foil(profile,u,(x-a)/(b-a),side,offset)
def location(profile,p,t):
    if profile is MAIN:return sat((61.+p.y*cosd(DIHEDRAL))/580.),t
    if profile is VERT:return sat((p.x+628.)/372.),sat((397.-p.z)/241.)
    return sat((p.y+156.)/429.),t
def section(profile,start,end,cut=None,control=False,full=True,root=True,tip=True):
    us=[start]+[v[0]for v in profile if start+1e-4<v[0]<end-1e-4]+[end]
    if full:
        ts=(.0,.07,.29,.581,.81,.94,1.) if control else \
           (.0,.011,.036,.087,.164,.278,.416,.587,.761,.91,1.)
    else:ts=(.0,.055,.269,.706,1.)
    q=[];pairs={}
    for s in S:
        rows=[];uv=[]
        for u in us:
            a,b,w=at(profile,u)
            pivot=(cut-a)/(b-a)if cut is not None else 1.
            fracs=[mix(pivot,1.,v)if control else mix(.0,pivot,v)for v in ts]
            ps=[foil(profile,u,t,s)for t in fracs]
            rows.append(ps);uv.append([location(profile,p,t)for t,p in zip(fracs,ps)])
        n=s*(Y if profile is VERT else Z)
        mat=FIN if profile is VERT else WING if s>0 else UNDER
        patch(rows,uv,mat,n)
        pairs[s]=rows
        q.append(rows)
    for k in (0,-1):
        for i in range(len(us)-1):
            a=pairs[1][i][k];b=pairs[1][i+1][k];c=pairs[-1][i+1][k];d=pairs[-1][i][k]
            n=(b-a).cross(d-a).unit()
            out=X if k==0 else -X
            if n.dot(out)<0.:n=-n
            col=EDGE if (control and not k)or(k and cut is not None)else TEAL
            quad(a,b,c,d,col,n)
    for k in (0,-1):
        if k==0 and not root or k<0 and not tip:continue
        row,pair=pairs[1][k],pairs[-1][k]
        n=(Z if profile is VERT else Y)*(-1 if k==0 else 1)
        for j in range(len(ts)-1):
            quad(row[j],row[j+1],pair[j+1],pair[j],EDGE if cut is not None else LIP,n)

def decal(profile,u,x,w,h,top,texture,s,material=MARK,lift=.36):
    if profile is VERT:
        # x horizontal in world, u points up along the fin.
        rows=[];uv=[]
        for j in range(5):
            q=u+h*(j/4.-.5)
            rows.append([at_x(profile,q,x+w*(i/6.-.5)*s,top,lift) for i in range(7)])
            uv.append([(i/6.,1.-j/4.)for i in range(7)])
        patch(rows,uv,material.uv(texture),Y*top)
    else:
        rows=[];uv=[]
        for j in range(3):
            q=x+h*(j*.5-.5)
            rows.append([at_x(profile,u+w*(i*.5-.5)*s*top,q,top,lift) for i in range(3)])
            uv.append([(i*.5,1.-j*.5)for i in range(3)])
        patch(rows,uv,material.uv(texture),Z*top)
def badge(profile,u,x,r,s,side,full=True):
    n=24 if full else 12
    rings=[]
    for f in ((.02,.37,.67,1.) if full else (.02,.61,1.)):
        row=[]
        for j in range(n):
            angle=tau*j/n
            a=f*cos(angle);b=f*sin(angle)
            p=at_x(profile,u+r*s*a*side,x+r*b,side,.53 if full else 1.4)
            row.append((p,(.5+.5*a,.5-.5*b)))
        rings.append(row)
    for r1,r2 in zip(rings,rings[1:]):
        for i,j in run(list(range(n))):
            points=[r1[i],r2[i],r2[j],r1[j]]
            ps=[z[0]for z in points]
            normal=(ps[1]-ps[0]).cross(ps[3]-ps[0]).unit()
            if side*normal.z<0:normal=-normal
            face(ps,MARK.uv('emblem'),normal,[z[1]for z in points])
    face([z[0]for z in rings[0]],MARK.uv('emblem'),Z*side,[z[1]for z in rings[0]])

def wing(full,s,damaged):
    # The per-wing frame uses its own span axis. All elevator and flap
    # cutbacks match the moving components at zero deflection.
    with frame((.0,61.,124.),X,DIHEDRAL):
        if full:
            section(MAIN,-34.,.0,full=True)
            section(MAIN,.0,258.8,-69.43)
            section(MAIN,258.8,496.,-49.43)
            section(MAIN,496.,520.,full=True)
        else:section(MAIN,-34.,520.,full=False)
        badge(MAIN,383.,5.,38.,s,1,full)
        if full:
            if s<0:badge(MAIN,383.,5.,38.,s,-1)
            for u in (62.,144.,217.,286.,381.,459.):
                x=foil(MAIN,u,.637,1).x
                decal(MAIN,u,x,18.1,6.3,1,'nostep',s)
            # Leading edge slat separation and small actuator fairings.
            for t in (1,-1):
                line=[foil(MAIN,u,.136,t,.17)for u,*_ in MAIN[2:-2]]
                pipe(line,.49,EDGE if t>0 else LIP,5)
            for u in (31.,139.,230.,281.,396.,479.):
                p=foil(MAIN,u,.168,-1,.0)
                bar(p-X*12.,p+X*10.,3.31,2.4,LIP,.43)
                cylinder(p+X*8.-Z*.79,p+X*16.-Z*1.14,1.42,METAL,7)
            for u in (47.,171.,231.,301.,444.):
                x=-69.5 if u<259 else -49.5
                q=at_x(MAIN,u,x,-1,.05)
                shell0=[(-16.,1.4,-3.3,-1.7),(-9.,4.1,-4.7,1.1),(9.,3.6,-4.6,2.),(13.,2.1,-2.8,1.6)]
                with frame(q):shell(shell0,7,CLOUD)
            # Landing lamp in the lower leading edge.
            loc=foil(MAIN,201.,.024,-1)
            box(loc-X*2.,(12.,27.,10.8),LIP,1.79)
            lamp(loc+X*4.06,X,4.87,BULB)
            lamp(loc+X*4.04+Y*8.46,X,2.64,IR)
            lamp(loc+X*4.04-Y*8.46,X,2.64,IR)
            # Short static dischargers at the clipped wing tip.
            for u in (503.,514.):
                p=foil(MAIN,u,.979,1)
                cylinder(p,p-X*22.,.64,EDGE,5,.31)
            if damaged:
                for u,x,r in ((68.,38.,7.2),(262.,11.,9.41),(477.,-27.,6.2),(427.,49.,4.8)):
                    if s<0:u-=24.
                    p=at_x(MAIN,u,x,1,.61)
                    hit(p,X,Y,Z,r)
                for k in range(3):
                    p=at_x(MAIN,489.+k*8.,37.,-1,.17)
                    pipe([p,p+V(-4.,2.,-7.),p+V(-11.,4.,-9.),p+V(-33.,4.,-7.)],.77,INK,5)
        with frame((28.,514.8,.0)):
            shell([(-77.,2.81,-2.9,3.2),(-49.,5.11,-4.61,4.8),
                   (-8.,5.3,-4.74,5.1),(4.,4.8,-4.1,4.5),(9.,2.93,-3.1,3.41)],9 if full else 6,TIP)
            lamp((6.,.0,.0),X,4.12,NAVL if s>0 else NAVR,full)
            lamp((1.,4.67,.0),Y,2.86,NAVL if s>0 else NAVR,full)
            if full:lamp((-77.1,.0,.0),-X,2.52,NAVW)
    # Bulged wheel bays under the root and a streamlined strut fairing.
    with frame((-53.,82.,109.)):
        shell([(-57.,6.1,3.6,10.2),(-46.,27.,-3.2,12.),(-27.,39.,-5.1,12.),
               (-5.,43.,-5.5,12.),(24.,38.,-4.6,11.),(45.,24.,.0,13.),(56.,3.,5.,12.)],
              12 if full else 7,LOW,.85)
        if full:
            cylinder((.0,.0,-5.64),(.0,.0,1.4),30.7,LINING*.59,19)
            disk((.0,.0,-5.79),-Z,29.9,LOW,19,ref=Y)
            for y in (-8.,9.):bar((-26.,y,-5.91),(24.,y,-5.91),.49,.34,LIP)
    if full:
        bar((-44.,103.,111.),(-40.,174.,118.),42.,6.8,LOW,1.34)
        for y in (119.,137.,167.):
            box((-39.,y,114.),(34.,4.03,4.58),LIP,.61)

def store(s,rocket,full):
    # Distinct forward gun pod and separate field of capped rocket tubes.
    p=POD if rocket else CANNON
    with frame((0.,p.y,p.z)):
        upper=42. if rocket else 23.
        points=[(-79.,-7.,upper),(111.,-7.,upper),(79.,-7.,upper-12.),(64.,-7.,9.),(-47.,-7.,9.)]
        prism(points,Y*14.,LOW)
        if full:
            for x in (-38.,43.):
                box((x,.0,upper-4.),(12.,19.,11.),LIP,1.68)
                for t in S:cap((x,9.74*t,upper-4.),Y*t,1.63,METAL,False)
            box((.0,.0,upper-3.),(192.,18.1,4.12),EDGE)
            label((.0,7.23,upper-9.),X*21.,Z*7.,'tape',MARK,n=Y)
        if rocket:
            n=20 if full else 10
            lathe(O,X,[(-113.,19.),(-106.,22.3),(-81.,22.4),(104.,22.43),
                       (137.,22.51),(157.,21.9),(165.,20.2)],PODTOP,n)
            disk((165.21,.0,.0),X,19.73,EDGE,n,ref=Y)
            disk((-113.31,.0,.0),-X,18.26,PODDARK,n,ref=Y)
            for i in range(7):
                a=tau*i/6
                q=V(165.48,.0 if i==6 else cos(a)*12.43,.0 if i==6 else sin(a)*12.43)
                disk(q,X,5.63,METAL,10 if full else 7,ref=Y)
                disk(q+X*.21,X,4.92,INK,10 if full else 7,ref=Y)
                if full:
                    disk(q+X*.33,X,3.91,PODDARK,10,ref=Y)
                    disk(q+X*.48,X,3.24,PIPE*.86,9,ref=Y)
                    disk(q-X*278.93,-X,4.66,INK,9,ref=Y)
            if full:
                for x,w,col in ((-107.,3.4,PIPE),(-77.,3.1,PODDARK),(-31.,5.6,PODDARK),
                               (57.,5.3,PODDARK),(113.,4.21,TRIM),(139.,3.3,LIP)):
                    cylinder((x,0.,0.),(x+w,.0,.0),22.94,col,18,cap=False)
                for t in S:
                    bar((-101.,21.31*t,-7.2),(123.,21.31*t,-7.2),1.53,1.81,PODDARK)
                    label((83.,22.58*t,2.),X*29.*t,Z*12.7,'tape',MARK,n=Y*t)
        else:
            shell([(-128.,3.9,1.4,7.6),(-106.,8.1,-7.4,10.3),(-72.,12.3,-12.1,12.6),
                   (-24.,13.8,-13.9,13.8),(76.,14.2,-14.1,14.2),(106.,11.1,-12.1,12.1),
                   (121.,8.7,-8.4,8.4)],15 if full else 8,CLOUD,.84)
            lathe(O,X,[(116.,7.74),(123.,8.01),(131.,7.31),(136.,4.6),(175.,3.91),
                       (180.,4.41),(191.,4.41),(193.,3.94)],GUN,12 if full else 7)
            disk((193.13,.0,.0),X,2.91,INK,9 if full else 6)
            if full:
                for x in (136.,143.,159.,178.):
                    cylinder((x,.0,.0),(x+2.6,.0,.0),4.92,PIPE,11,cap=False)
                box((-2.,.0,-13.),(46.,9.1,3.21),LINING,.74)
                panel((-2.,.0,-14.72),Y*7.,X*41.,VENT,-Z)
                for t in S:
                    label((43.,14.33*t,.0),X*24.*t,Z*8.1,'tape',MARK,n=Y*t)
                    label((83.,14.3*t,.0),X*18.*t,Z*6.4,'warning',MARK,n=Y*t)
                    for x in (-63.,-21.,72.):
                        bar((x,11.31*t,9.),(x,11.31*t,-9.),1.8,1.8,LIP)

def fin(full,damaged):
    if full:
        section(VERT,154.,186.)
        section(VERT,186.,396.,-531.91)
    else:section(VERT,154.,396.,full=False)
    for s in S:
        decal(VERT,266.,-468.,78.,41.,s,'serial',s,lift=.63)
        if full:
            decal(VERT,314.,-489.,57.,29.,s,'site',s,lift=.53)
            if damaged and s>0:
                p=at_x(VERT,240.,-416.,s,.53);hit(p,X,Z,Y*s,7.1)
    if full:
        pipe([foil(VERT,z,.03,1)for z,*_ in VERT[2:-1]],1.37,LIP,7)
        with frame((-503.,.0,394.)):
            shell([(-26.,2.87,-2.,2.4),(-13.,4.62,-2.11,4.01),
                   (11.,4.42,-2.61,2.71),(19.,2.74,-1.6,1.72)],8,TEAL)
            lamp((18.1,.0,.0),X,2.32,NAVR)
        for z in (205.,278.,353.):
            for s in S:cap(at_x(VERT,z,-523.,s,.61),Y*s,1.27,LIP,False)
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            if full:
                section(STAB,7.,188.,-511.91)
                section(STAB,188.,199.)
                for u in (53.,159.):
                    p=at_x(STAB,u,-508.,-1)
                    bar(p-X*13.,p+X*7.,4.17,2.61,TEAL,.49)
                for u in (118.,171.):
                    p=foil(STAB,u,.064,1,.16)
                    cap(p,Z,.92,MAG,False)
                for u in (188.,194.):
                    p=foil(STAB,u,.97,1)
                    cylinder(p,p-X*17.,.49,EDGE,5,.26)
            else:section(STAB,7.,199.,full=False)

def controls():
    for s in S:
        suffix='L'if s<0 else 'R'
        for profile,name,cut,a,b in ((MAIN,'Flap',-69.5,.0,258.8),(MAIN,'Aileron',-49.5,259.,496.)):
            m=start(name+suffix)
            with frame(axes=(X,Y*s,Z)),frame((-cut,-a,.0)):
                section(profile,a+.13,b-.15,cut-.34,True)
                if name=='Aileron':
                    q=foil(profile,a+154.,.937,1,.23)
                    box(q,(5.,73.,1.12),LIP,.31)
                    for i in range(4):
                        u=q.y-31.+i*20.
                        cap(at_x(profile,u,q.x,1,1.02),Z,.73,METAL,False)
                else:
                    for u in (27.,81.,174.,229.):
                        p=foil(profile,u,.937,-1,.0)
                        bar(p-X*6.,p+X*23.,2.83,1.92,LIP,.18)
            finish(m,14,12.,.31)
    m=start('Elevator')
    with frame(-ELEVATOR):
        for s in S:
            with frame(axes=(X,Y*s,Z)):
                section(STAB,16.2,187.73,-512.29,True)
                bar((-565.,45.,192.4),(-554.,145.,191.71),7.42,1.71,LIP)
                for u in (47.,91.,138.):
                    p=foil(STAB,u,.86,1,.14)
                    box(p,(8.62,2.23,.86),TEAL)
    finish(m,18,15.,.41)
    m=start('Rudder')
    with frame(-RUDDER):
        section(VERT,186.46,395.74,-532.51,True)
        for s in S:
            p=at_x(VERT,261.,-575.,s,.13);q=at_x(VERT,332.,-569.,s,.13)
            bar(p,q,1.2,22.,TEAL,up=X)
            for z in (269.,323.):
                cap(at_x(VERT,z,-572.,s,1.42),Y*s,1.31,METAL,False)
        for z in (374.,389.):
            p=foil(VERT,z,.988,1)
            cylinder(p,p-X*15.,.54,TEAL,5,.31)
        lamp((-616.,.0,221.),-X,3.21,NAVW)
    finish(m,16,14.,.4)
if __name__=='__main__':controls()
