"""Directional tread, vented beadlock hub and independent front/rear hardware."""
from quad_core import *
TIRE=paint('f9f8f2',.84,.01,.0,1.,'qtire')
TREAD=paint('9a9993',.83,.03,.0,.98,'qdirt')
BLOCK=paint('504f48',.82,.03,.0,.97,'qpoly')
FACE=paint('62645c',.76,.04,.0,.91,'qpoly')
def sidewall(f):
    # The raised shoulder is blended into a sidewall with concentric grooves.
    trace=[(-13.1,16.),(-13.4,21.),(-13.4,25.),(-12.4,28.),(-10.2,30.4),(-6.,31.3),
           (.0,31.7),(6.,31.3),(10.2,30.4),(12.4,28.),(13.45,25.),(13.6,22.),(13.2,18.),(12.4,16.)]
    if not f:trace=[(-12.,16.),(-13.4,25.),(-9.5,32.),(.0,33.6),(9.5,32.),(13.4,25.),(12.,16.)]
    n=42 if f else 12
    normals=[]
    for i,(y,r)in enumerate(trace):
        y0,r0=trace[max(i-1,0)];y1,r1=trace[min(i+1,len(trace)-1)]
        normals.append(V(.0,r0-r1,y1-y0).unit())
    for i,((a,r),(b,t))in enumerate(pairs(trace)):
        side=a>=10.1 or b< -10.1
        for k in range(n):
            angle=k*360./n
            p,q=(V(sind(t0),.0,cosd(t0)) for t0 in (angle,angle+360./n))
            pts=(p*r+Y*a,q*r+Y*a,q*t+Y*b,p*t+Y*b)
            def ns(i,u):return u*normals[i].z+Y*normals[i].y
            nn=(ns(i,p),ns(i,q),ns(i+1,q),ns(i+1,p))
            if side:
                uv=[(.5+v.x/64.,.5-v.z/64.)for v in pts]
                face(pts,TIRE,nn,uv)
            else:
                face(pts,TREAD,nn,[((k%7+u)/7.,.5-v.y/28.)for u,v in zip((0,1,1,0),pts)])
def lug(a,s,short,dirty):
    # Deep broken-V blocks have a worn crown and two distinct shoulder cuts.
    poly=[(-3.1,.37),(.84,.37),(3.3,5.63),(2.81,10.36),(.31,12.41),
          (-1.71,12.37),(-.86,7.23),(-3.46,3.8)]
    if short:poly=[(-2.01,.36),(.31,.36),(3.9,5.31),(3.1,9.73),(.77,11.86),(-1.,10.51),(-1.43,5.96)]
    with frame(O,Y,a):
        with frame(axes=(X,Y*s,Z)):
            lower=[];top=[]
            for x,y in poly:
                z=34.-.0191*y*y-.0151*x*x
                top.append(V(x*.89,y*.978,z))
                lower.append(V(x,y,z-3.57))
            c=sum(top,O)/len(top)
            for i,j in run(list(range(len(poly)))):
                u=top[i];v=top[j];a0=lower[i];b0=lower[j]
                n=(v-u).cross(a0-u).unit()
                if n.dot(u-c)<0.:n=-n
                quad(u,v,b0,a0,TREAD if dirty else BLOCK,n)
            for u,v in run(top):
                uv=[(.49+p.x*.071,.09+p.y*.063)for p in (u,v,c)]
                face([u,v,c],TREAD*1.14 if dirty else FACE,(v-u).cross(c-u).unit(),uv)
            # Squared inner studs and protective sidewall nubs.
            if not short:
                with frame((.37,11.61,29.03),X,-41.):
                    box(O,(3.47,5.33,2.52),TREAD if dirty else BLOCK)
            else:
                with frame((1.33,12.94,27.3),X,-62.):
                    box(O,(2.43,5.61,2.13),TREAD if dirty else BLOCK)
def rim(f):
    if not f:
        cylinder((.0,-12.1,.0),(.0,12.1,.0),16.7,CASE,12)
        disk((.0,12.26,.0),Y,15.11,BRAKE,12,ref=X)
        cylinder((.0,12.17,.0),(.0,13.63,.0),6.1,RIM,8)
        for k in range(6):
            with frame(O,Y,k*60.):
                panel((.0,12.47,10.31),X*3.47,Z*10.31,RIM,Y)
        return
    n=32 if f else 12
    cylinder((0.,-13.,0.),(.0,-8.,.0),16.7,IRON,n)
    lathe(O,Y,[(-12.9,16.3),(-11.1,15.2),(7.7,14.4),(10.1,15.),(11.9,15.6),
               (12.2,16.7),(12.9,17.1),(13.7,16.91),(13.89,15.2),(13.1,14.3),
               (11.4,13.8),(.0,13.4),(-7.,13.61)],CASE,n,cap=False)
    if f:
        ring((.0,13.43,.0),Y,17.09,15.21,.96,RIM,34)
        ring((.0,14.1,.0),Y,16.71,16.31,.21,STEEL,34)
        ring((.0,13.93,.0),Y,15.41,14.91,.37,ALU,34)
        cylinder((.0,-3.,.0),(.0,2.3,.0),12.8,DARK,22,12.3)
        disk((.0,2.41,.0),Y,12.3,BRAKE,25,ref=X)
        box((9.1,3.1,2.1),(4.6,3.31,9.11),SHOCK,.87)
        for k in range(16):
            p=V(16.08*sind(k*22.5),14.,16.08*cosd(k*22.5))
            cap(p,Y,.49,ALU,False)
        for k in range(6):
            with frame(O,Y,k*60.):
                poly=[V(x,11.9,z)for x,z in ((-2.87,4.),(1.71,4.),(4.33,13.8),
                      (1.11,14.8),(-1.71,11.11))]
                shell(poly,Y,3.69,RIM,.47)
                bar((-.71,12.,5.3),(1.54,12.14,12.4),.37,1.14,CRANK)
                bar((.0,10.1,5.3),(-3.93,10.1,13.97),2.13,2.41,IRON)
    else:cylinder((.0,-4.,.0),(.0,11.,.0),14.,CRANK,12)
    cylinder((.0,-7.,.0),(.0,12.7,.0),6.87,IRON,14 if f else 8)
    cylinder((.0,12.1,.0),(.0,13.16,.0),6.1,RIM,13 if f else 8)
    cylinder((.0,13.,.0),(.0,14.19,.0),3.7,DARK,11 if f else 8)
    if f:
        cylinder((.0,14.01,.0),(.0,14.41,.0),2.74,CRANK,6,flat=True)
        for a,b in corners:cap((3.57*a,13.16,3.57*b),Y,.96,STEEL,True)
        p=V(11.3,12.71,7.)
        cylinder(p,p+Y*1.78,.44,TAR,6)
def wheel(f):
    sidewall(f)
    if f:
        for i in range(22):
            for s in S:lug(i*360./22.+s*(1.7 if i%2 else 2.9),s,bool(i%2),rnd()<.17)
    else:
        for i in range(12):
            with frame(O,Y,i*30.):
                path=[V(.0,-11.,31.4),V(.0,-6.,33.61),V(.0,6.,33.61),V(.0,11.,31.4)]
                for a,b in pairs(path):quad(a-X*4.1,a+X*4.1,b+X*4.1,b-X*4.1,FACE,Z)
    rim(f)
def link():
    # Local Y is outboard. Both control triangles and the CV boot rotate
    # around X as a pair, with the outer pivot at Y36.
    for z in (-6.3,6.3):
        for s in S:
            p=V(10.3*s,.0,z)
            if z<0.:bar(p,(1.6*s,30.,z),2.31,2.66,CAGE,.47)
            else:
                # The upper links leave a central window for the coilover.
                bar(p,(6.4*s,24.3,z),2.31,2.66,CAGE,.47)
                bar((6.4*s,23.7,z),(1.54*s,30.,z),2.31,2.66,CAGE,.47)
            cylinder(p-X*2.7,p+X*2.7,2.1,IRON,8)
            cap(p+X*2.71*s,X*s,1.03,STEEL,False)
        if z<0.:
            prism([(-7.,11.,z-.97),(7.,11.,z-.97),(3.7,22.,z-.97),(-3.7,22.,z-.97)],Z*1.83,ARMOR)
            bar((-5.1,18.,z),(5.1,18.,z),2.1,3.14,DARK)
        else:
            prism([(-10.,2.,z-.97),(10.,2.,z-.97),(8.7,9.,z-.97),(-8.7,9.,z-.97)],Z*1.83,ARMOR)
        cylinder((0.,29.,z-2.31),(0.,29.,z+2.31),3.1,CRANK,8)
    for s in S:
        bar((s*4.21,17.,-6.),(s*4.21,24.,-4.1),2.1,3.7,IRON,.41)
        cap((5.31*s,22.5,-4.5),X*s,1.07,ALU)
    cylinder((-5.2,22.5,-4.5),(5.2,22.5,-4.5),1.19,STEEL,8)
    bar((.0,29.,-6.2),(.0,29.,6.2),3.1,4.21,IRON)
    cylinder((.0,-5.,.0),(.0,35.,.0),1.67,STEEL,10)
    for k in (3.,24.6):
        cylinder((.0,k-4.,.0),(.0,k+4.,.0),2.9,RUBBER,10)
        for j in range(4):
            q=V(.0,k-3.1+j*2.,.0)
            cylinder(q,q+Y,3.1+.36*j,TRIM,9)
    cylinder((0.,31.,0.),(.0,34.,.0),5.41,CRANK,10)
    pipe0([(8.,-3.,3.),(9.3,5.,.0),(7.1,16.,.76),(7.1,25.,1.4),(5.,28.,1.9)],.61,HOSE,5)
    cylinder((.0,6.,.0),(.0,20.,.0),1.31,CRANK,8)
def shock():
    # X is the 48 cm uncompressed centerline. The rig applies the measured
    # distance between the pivot pins to the entire coil and damper.
    for x in (.0,48.):
        a=V(x,.0,.0)
        cylinder(a-Y*2.73,a+Y*2.73,2.9,IRON,10)
        cylinder(a-Y*2.8,a+Y*2.8,1.67,DARK,8)
    cylinder(X*1.,X*46.,1.33,SLIDE,12)
    cylinder(X*18.,X*46.,2.46,CRANK,11)
    cylinder(X*24.,X*42.,2.63,SUN,11)
    for x in (4.,41.):
        cylinder(X*x,X*(x+1.63),4.19,IRON,11)
        cylinder(X*(x+.56),X*(x+1.1),4.27,STEEL,11)
    cylinder(X*11.,X*18.,1.93,CAGE,9)
    pts=[]
    for i in range(83):
        t=i/82.
        phase=t*8.*tau
        pts.append(V(5.43+35.37*t,3.54*cos(phase),3.54*sin(phase)))
    pipe0(pts,.684,SHOCK,5)
    for x in (12.,14.,16.,18.,22.,37.,43.,45.):cylinder(X*x,X*(x+.83),2.71 if x>17. else 2.11,TRIM,9)
def build():
    for f in (True,False):
        m=start('Tire' if f else 'TireLow',97)
        wheel(f)
        finish(m,31 if f else 13,19.)
    m=start('Link');link();finish(m,21,14.)
    m=start('Shock');shock();finish(m,21,12.)
if __name__=='__main__':build()

