"""Reinforced concrete piers, lower stems, bearings and service ladders."""
from foundry import *

def shaft(rows0,finish,f,marine=True,repeat=4):
    # Every vertical multi-sided panel carries its own horizontal scale and
    # a shared tide line. The corners are curved in the formwork.
    count=3 if f else 1
    rings0=[[V(x+u,y+v,z)for u,v in rounded(w,d,r,count)] for z,x,y,w,d,r in rows0]
    for k,(a,b)in enumerate(rows(rings0)):
        v0=(rows0[-1][0]-rows0[k][0])/(rows0[-1][0]-rows0[0][0])
        v1=(rows0[-1][0]-rows0[k+1][0])/(rows0[-1][0]-rows0[0][0])
        for i,(p,q)in enumerate(run(a)):
            u=b[i];v=b[(i+1)%len(b)]
            n=(q-p).cross(u-p).unit()
            j=i%(count+1)
            u0=j*.29/count
            u1=(j+1)*.29/count if j<count else 1.
            quad(p,q,v,u,finish,n,((u0,v0),(u1,v0),(u1,v1),(u0,v1)))
    face(rings0[-1],EDGE,Z)
    face(rings0[0],LOWSTONE,-Z)
def entablature(anchor,f):
    x=-54. if anchor else .0
    half=129. if anchor else 112.
    # A tapered hammerhead projects beyond the twin legs.
    yz=[(-511.,CAP),(-511.,-194.),(-493.,-216.),(-362.,-266.),
        (362.,-266.),(493.,-216.),(511.,-194.),(511.,CAP)]
    for s in S:
        with frame((x,.0,.0),axes=(X*s,Y,Z)):
            p=[V(half,y,z)for y,z in yz]
            face(p,CEMENT,X,[(.5+a.y/1022.,(-a.z+CAP)/130.)for a in p])
            if f:
                bar((half,.0,-146.),(half,502.,-146.),4.77,9.3,EDGE)
                bar((half,.0,-146.),(half,-502.,-146.),4.77,9.3,EDGE)
                for j in range(9):
                    y=(j-4)*106.
                    for z in (-169.,-207.):disk((half+.17,y,z),X,4.7,LOWSTONE,9)
                    if j in (2,4,6):bar((half,y,CAP),(half,y,-266.),3.,3.,LOWSTONE)
    for (a,b),(c,d)in run(yz):
        q=V(.0,d-b,a-c)
        p0=V(x-half,a,b)
        p1=V(x+half,a,b)
        p2=V(x+half,c,d)
        p3=V(x-half,c,d)
        if q.dot(V(.0,(a+c)*.5,(b+d)*.5+201.))<0.:q=-q
        quad(p0,p1,p2,p3,STONE,q.unit())
    if f:
        # Drain outlets and cantilevered red/green channel guides on either end.
        for s in S:
            with frame((x,.0,.0),axes=(X,Y*s,Z)):
                box((.0,512.,-171.),(81.,19.,62.),BLUE0,4.61)
                box((.0,524.,-167.),(69.,11.,47.),IRON,3.21)
                image((.0,529.77,-167.),Y,61.,36.,'cChevron')
                for t in S:
                    box((54.*t,514.,-163.),(27.,19.,36.),TRIM,2.1)
                    cover((54.*t,526.,-163.),Y,10.7,LAMP_G if t*s==1 else LAMP_R,True)
                    bar((54.*t,511.,-144.),(54.*t,542.,-144.),31.,4.,IRON)
                    cylinder((82.*t,472.,-141.),(82.*t,472.,-166.),8.1,RIVET,9)
                    bar((86.*t,477.,-156.),(86.*t,517.,-161.),6.4,6.,BLUE)
    else:
        for s in S:
            for t in S:cover((x+56.*t,512.*s,-166.),Y*s,11.4,LAMP_G if t*s==1 else LAMP_R,False)
def base_sill(f):
    shaft([(-1124.,.0,.0,238.,788.,45.),
           (-1109.,.0,.0,242.,806.,47.),
           (-993.,.0,.0,242.,806.,47.),
           (-983.,.0,.0,231.,791.,46.)] if f else [
           (-1124.,.0,.0,242.,806.,47.),(-983.,.0,.0,242.,806.,47.)],LOWSTONE,f,False)
    if f:
        for s in S:
            box((.0,386.*s,-1047.),(206.,41.,103.),IRON,5.1)
            for x in (-67.,.0,67.):
                bar((x,s*408.,-1087.),(x,s*408.,-1007.),11.,19.,TAR)
def fender(t,anchor,f):
    if anchor and t==1:return
    x=(114. if anchor else 74.)*t
    with frame((x,268.,-799.),axes=(X*t,Y,Z)):
        box((19.,.0,.0),(39.,86.,339.),IRON,3.31 if f else .0)
        box((43.,.0,.0),(19.,81.,319.),TAR,5.7 if f else .0)
        for k in (-112.,.0,112.):
            panel((52.77,.0,k),Y*71.,Z*19.,SUN,X)
        if f:
            for k in S:
                bar((52.,k*33.,-147.),(52.,k*33.,147.),8.,12.,RUB)
                for z in (-123.,-41.,41.,123.):
                    cap((54.,k*24.,z),X,3.8,NUT,True)
            for z in range(-144,145,72):
                box((19.,.0,z),(33.,97.,9.),DARK)
                for t in S:cap((24.,48.61*t,z),Y*t,3.61,NUT)
def service(s,f,anchor):
    # A short maintenance landing and fixed steel rung set sit below the
    # headstock. Their simplified collision is the support itself.
    w=148. if anchor else 112.
    box((.0,391.,-489.),(w,118.,13.),BLUE0,1.63 if f else .0)
    panel((.0,392.,-482.26),X*(w-9.),Y*107.,LATTICE,Z)
    for t in S:
        x=(w*.5-6.)*t
        bar((x,334.,-566.),(x,441.,-493.),9.,9.,BLUE)
        bar((x,441.,-492.),(x,441.,-392.),5.7,5.7,HOOP)
        bar((x,441.,-392.),(x,338.,-392.),5.7,5.7,HOOP)
    bar((-w*.5,441.,-392.),(w*.5,441.,-392.),5.7,5.7,HOOP)
    if not f:return
    bar((-w*.5,441.,-441.),(w*.5,441.,-441.),2.7,2.7,NUT)
    for t in S:
        x=24.1*t
        edge([(x,337.,-843.),(x,353.,-861.),(x,364.,-861.),
              (x,364.,-526.),(x,356.,-497.),(x,347.,-486.)],3.4,HOOP,6)
        for z in (-811.,-664.,-571.):
            bar((x,329.,z),(x,364.,z),6.,7.,BLUE0)
            cap((x,368.,z),Y,2.17,NUT)
        bar((x,364.,-548.),(x,364.,-596.),7.,7.,SUN)
        # Exposed chain retained by a clevis on the landing.
        pts=[(x*1.41,344.,-273.),(x*1.61,373.,-326.),
             (x*1.71,391.,-401.),(x*1.71,411.,-484.)]
        edge(pts,1.87,CABLE,5)
    for k in range(11):
        z=-852.+k*31.
        cylinder((-24.,364.,z),(24.,364.,z),2.16,NUT,7)
    sign((.0,446.,-422.),Y,69.,32.,'cStripe',True,IRON)
    edge([(51.,336.,-252.),(50.,372.,-281.),(53.,381.,-332.),
          (41.,346.,-432.),(41.,341.,-481.),(41.,341.,-732.)],4.7,IRON,7)
def stem(s,anchor,f):
    with frame(axes=(X,Y*s,Z)):
        w=230. if anchor else 148.
        rows0=[(BASE,.0,268.,w,149.,29.),(-981.,.0,268.,w,149.,29.),
               (-441.,.0,268.,w,143.,28.),(-355.,.0,268.,w,153.,29.),
               (-311.,.0,268.,w+17.,176.,31.),(-262.,.0,268.,w+29.,202.,32.)]
        shaft(rows0 if f else [rows0[0],rows0[2],rows0[-1]],PIER,f)
        if f:
            for z in (-324.,-608.,-919.):
                width=w+21. if z>-360. else w+4.
                shaft([(z-6.,.0,268.,width,162. if z>-360. else 152.,29.),
                       (z+2.,.0,268.,width,162. if z>-360. else 152.,29.)],
                       LOWSTONE,f)
        for t in S:fender(t,anchor,f)
        service(s,f,anchor)

def seats(s,anchor,f):
    with frame(axes=(X,Y*s,Z)):
        for y in (330.,491.):
            z=-79. if y>400. else -98.
            for t in ((-1,) if anchor else S):
                x=t*39.
                p=V(x,y,CAP)
                h=z-CAP
                box(p+Z*6.,(71.,57.,13.),IRON,2.21 if f else .0)
                box(p+Z*(h-5.),(67.,52.,11.),BLUE0,1.81 if f else .0)
                box(p+Z*(h*.5),(54.,43.,h-14.),TAR)
                if f:
                    for k in range(3):
                        box(p+Z*(14.+k*(h-23.)*.5),(57.,47.,2.81),NUT)
                    for i,j in corners:
                        q=p+V(31.*i,24.*j,12.6)
                        cylinder(q-Z*4.,q+Z*6.,2.47,NUT,7)
                        cap(q+Z*6.11,Z,2.71,ALUM)
        if f:
            bar((-69.,420.,-127.),(71.,420.,-127.),10.,7.,BLUE0)
            for t in S:
                edge([(t*67.,486.,-125.),(t*67.,506.,-124.),
                      (t*53.,517.,-115.),(t*36.,515.,-86.)],2.41,CABLE,5)
def socket(f):
    # A cast knee carries the outboard pair of pin plates. They remain fixed
    # while the common barrel mesh turns about the lower pin.
    box((18.,.0,-675.),(176.,701.,72.),STONE,8.71 if f else .0)
    box((91.,.0,-685.),(96.,725.,43.),BLUE0,4.7 if f else .0)
    for s in S:
        y=s*277.
        box((127.,y,-675.),(113.,94.,39.),DARK,3.17 if f else .0)
        for t in S:
            p=[V(x,y+t*34.,z)for x,z in ((84.,-703.),(193.,-703.),(196.,-648.),
               (187.,-618.),(149.,-603.),(92.,-642.))]
            prism(p,Y*(t*9.),BEAM)
            if f:
                for x in (108.,171.):cap((x,y+t*44.,-682.),Y*t,4.1,ZINC,True)
        cylinder((162.,y-46.,-639.),(162.,y+46.,-639.),19.,IRON,14 if f else 7)
        for t in S:
            if f:
                cylinder((162.,y+t*44.,-639.),(162.,y+t*52.,-639.),21.6,BLUE0,12)
                cap((162.,y+t*52.1,-639.),Y*t,9.7,CAP0,True)
            bar((29.,y+t*39.,-772.),(161.,y+t*39.,-687.),21.,21.,BLUE)
        if f:
            edge([(76.,y,-696.),(114.,y,-708.),(151.,y,-687.),(164.,y,-641.)],2.9,CABLE,6)
def pivot_cover(s,f):
    with frame(axes=(X,Y*s,Z)):
        p=[V(x,490.,z)for x,z in ((-.0,-112.),(128.,-111.),(168.,-77.),(168.,62.),
            (145.,108.),(23.,108.),(2.,76.))]
        prism(p,Y*35.,WEB)
        box((65.,506.,109.),(136.,39.,9.),PLATE,2.3 if f else .0)
        box((58.,506.,-117.),(114.,36.,41.),DARK,2.71 if f else .0)
        box((127.,506.,-97.),(21.,34.,32.),IRON)
        cylinder((.0,524.,.0),(.0,539.,.0),46.,IRON,17 if f else 7)
        cylinder((.0,537.,.0),(.0,544.,.0),35.,PLATE,14 if f else 6)
        if f:
            disk((.0,544.42,.0),Y,21.,IRON,12)
            cap((.0,544.66,.0),Y,11.61,NUT,True)
            for i in range(10):
                a=tau*i/10.
                cap((40.61*cos(a),539.2,40.61*sin(a)),Y,2.86,NUT)
            for x in (64.,114.,147.):
                bar((x,527.,-81.),(x,527.,78.),6.,5.,BLUE0)
                for z in (-69.,68.):cap((x,530.,z),Y,2.81,NUT,True)
            for z in (-98.,92.):bar((28.,529.,z),(143.,529.,z),4.4,5.41,SKY)
            sign((99.,532.,44.),Y,81.,31.,'cStripe',True)
            sign((104.,532.,-27.),Y,59.,31.,'cPanel',True)
            cover((126.,533.,3.),Y,8.,REF_YEL,True)
            edge([(32.,507.,112.),(33.,507.,126.),(118.,507.,126.),(131.,507.,111.)],2.94,HOOP,6)
        else:image((101.,525.31,46.),Y,87.,37.,'cStripe')
def footing(f):
    mod=Module('Foot',f)
    mod.part('Extension')
    for s in S:
        with frame(axes=(X,Y*s,Z)):
            shaft([(-600.,.0,268.,229.,148.,29.),(.0,.0,268.,229.,148.,29.)],LOWSTONE,f)
            if f:
                shaft([(-18.,.0,268.,235.,154.,31.),(.0,.0,268.,235.,154.,31.)],IRON,f)
    mod.save()
def substructure(anchor,f):
    from gatehouse import gatepost,signalpost
    tag='Pivot' if anchor else 'Pier'
    mod=Module(tag,f)
    mod.part(tag+'Cap')
    entablature(anchor,f)
    for s in S:
        mod.part(side(tag+'Stem',s))
        stem(s,anchor,f)
        mod.part(side(tag+'Bearing',s))
        seats(s,anchor,f)
    mod.part(tag+'Sill')
    base_sill(f)
    if anchor:
        mod.part('PivotSocket')
        socket(f)
        mod.part('GatePost')
        gatepost(f)
        mod.part('SignalPost')
        signalpost(f)
        for s in S:
            mod.part(side('PivotRim',s))
            pivot_cover(s,f)
    mod.save()
if __name__=='__main__':
    for full in (True,False):
        footing(full)
        substructure(False,full)
        substructure(True,full)
