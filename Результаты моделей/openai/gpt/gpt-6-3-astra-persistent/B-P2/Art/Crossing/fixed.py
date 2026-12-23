"""Pony Pratt spans and abutment ramps for the Scoglio Alto causeway."""
from roadway import *

def gusset(x,high=False,full=True):
    # The outer and inner plates bind the angle sections at each panel node.
    z=TOP if high else BEAR
    w=39. if high else 48.
    t=-1. if high else 1.
    pts=[(-w,-15.),(w,-15.),(w,17.),(23.,47.),(13.,52.),(-13.,52.),(-23.,47.),(-w,17.)]
    for s in S:
        plate=[V(x+u,TRUSS+17.9*s,z+v*t)for u,v in pts]
        if full:prism(plate,Y*(2.43*s),BLUE0)
        edgepts=[p+Y*2.59*s for p in plate]
        uv=[(.5+u*.49/w,.96-(v+15.)*.0137)for u,v in pts]
        face(edgepts,BEAM*(.87 if high else .73),Y*s,uv,tone=[.79,.93,.97,1.04,.91,.86,1.,1.02])
        if not full:continue
        bar((x-w+2.,TRUSS+20.1*s,z-13.*t),(x+w-2.,TRUSS+20.1*s,z-13.*t),2.26,2.71,PLATE)
        for i,j in [(-27.,-4.),(27.,-4.),(-12.,-4.),(12.,-4.),(-25.,11.),(25.,11.),(-8.,17.),(8.,17.),(-8.,35.),(8.,35.)]:
            c0=V(x+i,TRUSS+20.57*s,z+j*t)
            cap(c0,Y*s,2.67,ALUM if j>12 else NUT,full=s>0 and abs(j)<10.)
            if j==35:
                strap(c0+Y*.23*s-Z*3.,c0+Y*.23*s-Z*8.6,1.41,Y*s,STAIN)
    if high and full:
        box((x,TRUSS,TOP+18.),(31.,37.,2.71),CAP0)
        for i,j in corners:cap((x+i*10.,TRUSS+j*12.,TOP+19.51),Z,1.97,NUT)
def endshoe(f,x,t):
    y=TRUSS
    box((x,y,-58.),(51.,41.,42.),BLUE0,2.43 if f else .0)
    if f:
        for i in S:
            q=[V(x+u*t,y+20.67*i,z)for u,z in
               ((-19.,-71.),(42.,-71.),(42.,-26.),(29.,5.),(9.,6.),(-19.,-31.))]
            prism(q,Y*i*1.35,BLUE0)
            for dx,z in ((-9.,-56.),(26.,-56.),(12.,-28.),(21.,-8.)):
                cap((x+dx*t,y+i*22.2,z),Y*i,2.73,ALUM)
def truss(i,s,f):
    a=i*BAY;b=a+BAY
    p,q=top_chord(i)
    with frame(axes=(X,Y*s,Z)):
        beam((a,TRUSS,BEAR),(b,TRUSS,BEAR),40.,71.,BLUE,WEB,f)
        beam((p,TRUSS,TOP),(q,TRUSS,TOP),38.,38.,BEAM,SKY,f)
        if f:
            # Closed upper chord with an inner dark seam and an outward drip strip.
            for j in S:
                box(((p+q)*.5,TRUSS+j*13.8,TOP),(q-p,3.8,32.),BEAM)
                bar((p,TRUSS+j*17.,TOP-15.),(q,TRUSS+j*17.,TOP-15.),3.8,4.21,SALT)
            for xx in (a+139.,a+463.):
                bar((xx,488.,-76.),(xx,488.,-5.),3.,5.,IRON)
                bar((xx,518.,-76.),(xx,518.,-5.),3.,5.,IRON)
                bar((xx,488.,-72.),(xx,518.,-72.),3.,6.,IRON)
                for j in S:
                    box((xx,TRUSS+14.2*j,-42.),(34.,7.,53.),PLATE)
                    for dx,dz in corners:cap((xx+dx*11.,TRUSS+18.*j,-42.+dz*19.),Y*j,2.34,NUT)
            # Flexible conduit clips span interior joints with gentle sag.
            edge([(a,521.4,-61.),(a+112.,526.,-67.),(a+251.,526.,-64.),
                  (a+293.,521.4,-61.),(a+451.,526.,-67.),(b,521.4,-61.)],2.74,CABLE,6)
            for k in range(3):
                x=a+21.+k*201.
                bar((x,517.,-44.),(x,527.,-66.),4.,3.,PLATE)
            for x in (444.,774.,1676.,1956.):
                if a<x<b:
                    box((x,TRUSS,337.97),(44.,40.,1.9),PLATE)
                    for j in S:
                        cap((x+j*17.,TRUSS+j*13.,339.),Z,1.77,NUT)
                        stamp((x+9.*j,TRUSS+4.*j,339.11),Z,2.7,CAP0,5)
        else:
            for j in S:
                box(((a+b)*.5,TRUSS+j*15.,-43.),(b-a,4.,51.),DARK)
        for x in posts(i):
            beam((x,TRUSS,BEAR+7.),(x,TRUSS,TOP-7.),32.,28.,BEAM,SKY,f)
            gusset(x,False,f)
            gusset(x,True,f)
            if f:
                for z in (51.,137.,223.):
                    box((x,TRUSS,z),(26.,31.,4.),PLATE)
                    for j in S:cap((x,TRUSS+j*16.1,z),Y*j,1.88,NUT)
                for s0 in S:
                    q0=V(x+3.,TRUSS+s0*16.,162.)
                    bar(q0-Z*8.,q0+Z*8.,4.71,2.4,BLUE0)
        for x0,z0,x1,z1 in webs(i):
            main=x0==21. or x1==2379.
            p0=V(x0,TRUSS,z0)
            p1=V(x1,TRUSS,z1)
            direction=(p1-p0).unit()
            lean=direction.cross(Y)
            u=p0+direction*14.;v=p1-direction*14.
            beam(u,v,35. if main else 28.,39. if main else 23.,BEAM if main else BLUE,SKY,f)
            if main and not f:
                c=mix(u,v,.41)
                for j in S:label(c+Y*(14.3*j),direction*(87.*j),lean*24.,'cStripe',SIGNS,n=Y*j)
            if f:
                # The wider end posts are enclosed steel boxes over the bearing.
                if main:
                    for side0 in S:
                        bar(u+Y*13.61*side0,v+Y*13.61*side0,3.57,34.3,BEAM,.0,up=lean)
                    c=mix(u,v,.41)
                    for j in S:
                        d=c+Y*15.61*j
                        label(d,direction*(87.*j),lean*24.,'cStripe',SIGNS,n=Y*j)
                for j in range(2 if main else 3):
                    c=mix(u,v,(j+1.)/(3. if main else 4.))
                    bar(c-direction*5.31,c+direction*5.31,36. if main else 29.,36. if main else 21.,PLATE,up=lean)
                    for j0 in S:cap(c+Y*(j0*(18.1 if main else 14.6)),j0*Y,2.01,NUT)
        if i in (0,3):
            endshoe(f,28. if i==0 else 2372.,1. if i==0 else -1.)
            if (i==0 and s==1)or(i==3 and s==-1):
                sign((300. if i==0 else 2100.,524.,-41.),Y,87.,53.,'cMarker',f,BLUE0)
            if f:
                # Sight marker on the approach side of each inclined end post.
                x=42. if i==0 else 2358.
                sign((x,524.,-41.),Y,38.,31.,'cChevron',True)
                x=104. if i==0 else 2296.
                bar((x,TRUSS,13.),(x,TRUSS,98.),10.,8.,BLUE0)
                c=V(x,TRUSS,83.)
                for j in S:cover(c+X*j*5.,X*j,6.1,REF_YEL,True)
def streetlight(s,f):
    with frame(axes=(X,Y*s,Z)):
        y=TRUSS
        x=1200.
        box((x,y,341.),(49.,43.,11.),BLUE0,1.84 if f else .0)
        cylinder((x,y,344.),(x,y,389.),15.4,TRIM,12 if f else 7,12.)
        cylinder((x,y,381.),(x,y,625.),9.3,PLATE,14 if f else 7,6.8)
        edge([(x,y,616.),(x,y,641.),(x,493.,655.),(x,471.,665.),
              (x,423.,664.),(x,303.,650.)],6.7,HOOP,9 if f else 5)
        bar((x,494.,565.),(x,392.,662.),6.,5.,BLUE0)
        if f:
            for a,b in corners:cap((x+a*19.,y+b*16.,346.71),Z,2.64,NUT,True)
            for z in (394.,501.,581.,627.):
                cylinder((x,y,z-4.),(x,y,z+4.),10.9,BLUE0,9)
                bar((x-11.,y,z),(x+11.,y,z),6.,5.,IRON)
                cap((x+11.1,y,z),X,1.81,NUT,False)
            box((x,520.,437.),(41.,26.,56.),BLUE0,2.67)
            box((x,533.,437.),(37.,3.1,48.),PLATE,1.21)
            image((x,534.81,439.),Y,31.,22.,'cPanel')
            edge([(x,514.,336.),(x-17.,514.,352.),(x-17.,517.,416.)],1.61,CABLE,5)
            edge([(x,522.,454.),(x,516.,504.),(x,514.,585.),(x,502.,636.)],2.,CABLE,5)
            for q in (434.,463.):bar((x-17.,515.,q),(x+17.,515.,q),3.,4.,NUT)
            # Horizontal paired sign brackets above the service walk.
            for i in S:
                at=x+i*61.
                bar((x,517.,339.),(at,517.,334.),7.,7.,BLUE0)
                bar((at,516.,334.),(at,518.,403.),5.,6.,BLUE0)
            sign((x,524.,376.),Y,182.,65.,'cName',True,IRON)
            # Marker lamp and fold-down aerial connection.
            bar((x,y,533.),(x,531.,529.),5.,7.,IRON)
            cover((x,532.,529.),Y,5.61,LAMP_A,True)
            c=V(x,381.,654.)
            edge([(x,475.,657.),(x,433.,629.),(x,367.,623.),(x,288.,641.)],1.61,CABLE)
        else:sign((x,521.,376.),Y,182.,65.,'cName',False)
        # Recessed luminaire with modular diffuser cells and a salt visor.
        p=V(x,268.,646.)
        box(p,(42.,91.,16.),BLUE0,4.51 if f else .0)
        box(p-Z*7.,(39.,84.,6.),TRIM,1.47 if f else .0)
        panel(p-Z*10.17,X*34.,Y*78.,GLOW,-Z)
        if f:
            for k in range(6):
                yy=229.+k*15.6
                bar((x-19.,yy,635.),(x+19.,yy,635.),2.21,2.4,IRON)
                bar((x-17.,yy,654.),(x+17.,yy,654.),2.1,4.21,PLATE)
            bar((x,225.,635.),(x,311.,635.),2.21,2.34,IRON)
            for j in S:
                bar((x+j*18.,225.,636.),(x+j*18.,311.,636.),3.11,4.34,ALUM)
                for t in S:cap((x+j*18.,268.+t*38.,656.),Z,1.41,NUT)
def road(ramp,f):
    mod=Module('Ramp' if ramp else 'Light',f)
    k='Ramp' if ramp else ''
    for i in range(2 if ramp else 4):
        for s in S:
            mod.part(bay(k+'Lane',i,s))
            lane(i,s,f,ramp)
            mod.part(bay(k+'Barrier',i,s))
            barrier(i,s,f)
            mod.part(bay(k+'Walk',i,s))
            walkway(i,s,f,ramp)
            if not ramp:
                mod.part(bay('Truss',i,s))
                truss(i,s,f)
        mod.part(k+'Frame'+str(i))
        frame_bay(i,f)
    if not ramp:
        for s in S:
            mod.part(side('Lamp',s))
            streetlight(s,f)
    mod.save()
if __name__=='__main__':
    for ramp in (False,True):
        for full in (True,False):road(ramp,full)
