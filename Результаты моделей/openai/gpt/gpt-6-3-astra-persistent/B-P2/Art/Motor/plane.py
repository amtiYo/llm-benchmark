"""D-76 high-wing four-turbofan transport in jump configuration."""
from forge import *
from fleet import disk,handle,round_light,CAST
from look import view
import sys
PAINT=paint('697678',.58,.19,0,.89)
PANEL=paint('768184',.61,.12,0,.86,'skin')
BELLY=paint('636e70',.56,.18,0,.89)
DORSAL=paint('5d696b',.6,.15,0,.89)
EDGE=paint('535e60',.54,.29,0,.89)
RADOME=paint('3b4548',.59,.07,0,.76)
METAL=paint('9ba09d',.43,.57)
SHINE=paint('b9bbb3',.31,.71)
GLOSS=paint('243941',.16,.45,.009,.21,'glass')
HATCH=paint('4c585b',.58,.1,0,.71)
STRIPE=paint('c69444',.58,.14)
REDNAV=paint('ff2510',.32,0,16,.04)
GRNNAV=paint('2fff9b',.32,0,13,.04)
WHITENAV=paint('ffedd4',.3,0,13,.04)
SHADOW=paint('222727',.78,.07)
POINTS=[(-680,264,-78,392),(-478,265,-78,394),(-274,265,-78,394),(-72,265,-78,394),(128,265,-78,394),(327,265,-78,394),(527,265,-78,394),(710,263,-74,393),(815,258,-66,389),(928,253,-54,383),(1010,247,-45,372),(1093,235,-31,360),(1164,222,-19,341),(1224,206,-6,314),(1288,186,7,277),(1336,169,18,238),(1383,147,31,208),(1434,117,43,189),(1480,84,63,171),(1512,51,82,150),(1526,21,98,133),(1530,3,111,118)]
FULL=True
def sp(a,p=.852):
    return copysign(abs(a)**p,a)
def radii(x):
    for (a,w,b,t),(c,ww,bb,tt) in zip(POINTS,POINTS[1:]):
        if x<=c:
            u=(x-a)/(c-a)
            return mix(w,ww,u),mix(b,bb,u),mix(t,tt,u)
    return POINTS[-1][1:]
def fus(x,a,pad=0):
    w,b,t=radii(x)
    return V(x,(w+pad)*sp(sind(a)),(t+b)*.5+((t-b)*.5+pad)*sp(cosd(a)))
def hull():
    n=48 if FULL else 20
    rows=POINTS if FULL else [POINTS[i] for i in (0,3,7,9,11,13,15,17,19,21)]
    sections=[[fus(x,j*360/n) for j in range(n)] for x,*_ in rows]
    def material(i,j):
        x=rows[i][0]
        if x>=1383:return RADOME if x<1512 else RADOME*.88
        if n*.325<j<n*.675:return BELLY*rnd(.93,1.04)
        if j>n*.88 or j<n*.12:return DORSAL*rnd(.97,1.03)
        return PANEL*rnd(.99,1.05) if FULL else PAINT
    skin(sections,material,smooth=True,caps=False)
    face(sections[-1],RADOME,X)
    # Aft hatch frame and open interior bore.
    inner=[]
    for j in range(n):
        a=j*360/n
        y=206*sp(sind(a),.24)
        z=123+123*sp(cosd(a),.24)
        inner.append(V(-680,y,z))
    for j in range(n):
        k=(j+1)%n
        quad(sections[0][j],sections[0][k],inner[k],inner[j],HATCH,-X)
        a,b=inner[j:j+2] if j<n-1 else (inner[j],inner[0])
        v=V(0,-a.y,123-a.z)
        quad(a,b,b+X*868,a+X*868,SHADOW*.7,v.unit())
    face([p+X*866 for p in inner],BLACK*.54,-X)
    for s in S:
        for i in range(4 if FULL else 2):
            x=-615+i*196
            box((x,119*s,225),(81,12,8),REDNAV if i%2==0 else WHITENAV*.72,omit=(3,))
            box((x,193*s,62),(162,15,108),RED*.57)
            box((x,171*s,35),(161,36,12),RED*.7)
    if FULL:
        for x in (-675,708,996,1350,1383):
            loop=[fus(x,j*360/48,1) for j in range(48)]
            pipe(loop,1.25,EDGE,5,loop=True)
        for s in S:
            for i in range(5):
                x=(-552.5,-212.5,42.5,297.5,552.5)[i]
                c=V(x,265*s,155)
                cylinder(c,c+Y*s*3,26,EDGE,16)
                disk(c+Y*s*3.25,Y*s,21.5,GLOSS,18)
                torus(c+Y*s*3.3,Y,23.1,1.45,DARK,18,5)
            # Cabin access doors, inspection stencils and avionics vents.
            for x in (-596,783):
                side=265 if x<0 else 261
                points=[]
                for dx,dz in rounded(89,184,11,2):
                    a=degrees(acos(max(-1,min(1,sp((dz-3)/236,1/.852)))))
                    points.append(fus(x+dx,a*s,1.5))
                pipe(points,1.58,HATCH,5,loop=True)
                p=V(x,side*s,158)
                handle(p+V(-14,0,-13),p+V(12,0,-13),Y*s,4,1.37,EDGE)
                label(p+V(0,1.9*s,-42),X*63*s,Z*17,'rescue',WHITE*.82)
            for x in (448,880):
                c=fus(x,80*s,1.4)
                panel(c,X*44,Z*29,EDGE.uv('vent'),Y*s)
            q=fus(41,72*s,2.4)
            disk(q,Y*s,39,paint('b3bfc1',.58,.17,0,.84,'roundel'),22,ref=X*s)
            label(fus(256,72*s,7),X*229*s,Z*34,'flight',paint('afb7bd',.62,.12))
            label(fus(929,91*s,5),X*109*s,Z*46,'stencil',WHITE*.82)
    # Refueling bump, pressure probes and blade antennas.
    if FULL:
        sphere((508,0,390),(133,89,29),PAINT,21,7)
        for x,z,h in ((-569,388,60),(685,392,44),(928,375,37)):
            pts=[V(x-31,-3,z-9),V(x+29,-3,z-9),V(x+7,-3,z+h),V(x-14,-3,z+h)]
            prism(pts,Y*6,EDGE)
        for s in S:
            cylinder((1282,181*s,115),(1350,194*s,112),2.71,STEEL,7,r2=1.44)
            cylinder((1320,157*s,100),(1389,167*s,94),2.2,DARK,7,r2=1.14)
        round_light((230,0,-79),-Z,8,REDNAV,EDGE,10)
    # Closed nose wheel bay.
    for s in S:
        with frame((882,36*s,-56),Y,-7):
            box(O,(246,71,12),BELLY,.92 if FULL else 0)
            if FULL:
                box((54,0,-6.41),(92,59,2),EDGE)
                panel((54,0,-7.7),X*88,Y*55,PANEL,-Z)
def cockpit():
    # Green-tinted glazing wraps from side to side over the falling nose.
    control=[(0,1192,1331),(14,1182,1322),(27,1164,1305),(39,1125,1277),(50,1069,1238),(59,1028,1194),(67,993,1147),(74,987,1076)]
    for s in S:
        rows=[]
        for a,x0,x1 in control:
            rows.append([fus(mix(x0,x1,v/4),s*a,4) for v in range(5)])
        for k in range(len(rows)-1):
            for j in range(4):
                a,b,c,d=rows[k][j],rows[k+1][j],rows[k+1][j+1],rows[k][j+1]
                n=(b-a).cross(d-a).unit()
                if n.x<0:n=-n
                quad(a,b,c,d,GLOSS,n,((0,j/4),(1,j/4),(1,(j+1)/4),(0,(j+1)/4)))
        for j in (0,4):pipe([row[j] for row in rows],3.7,EDGE,6)
        for k in (0,2,4,6,7):
            if k!=0 or s==1:
                pipe(rows[k],3.8,EDGE,6)
        if FULL:
            for k in (1,3):
                a=rows[k][4];b=rows[k-1][1]
                pipe([a+Z*5,mix(a,b,.36)+Z*8,b+Z*5],1.3,BLACK,5)
            for k in (0,2,4):round_light(rows[k][4]+V(3,3*s,4),V(.7,.3*s,.65),3.7,DARK,EDGE,7)
def aft():
    # Upsweep leaves an open angular portal for both tail actuators.
    stations=[(-680,264,157,235,-34),(-741,257,163,228,-24),(-873,239,190,204,-7),(-1034,216,236,159,3),(-1186,187,269,134,2),(-1355,145,302,112,3),(-1542,97,338,94,5),(-1673,68,359,73,4),(-1790,19,388,31,1)]
    n=28 if FULL else 12
    rows=[]
    for x,w,z,h,ae in stations:
        row=[]
        for j in range(n+1):
            theta=mix(ae,180-ae,j/n)
            row.append(V(x,w*sp(cosd(theta)),z+h*sp(sind(theta))))
        rows.append(row)
    for i in range(len(rows)-1):
        for j in range(n):
            a,b,c,d=rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]
            nrm=(b-a).cross(d-a).unit()
            radial=V(0,a.y,a.z-stations[i][2])
            if nrm.dot(radial)<0:nrm=-nrm
            quad(a,b,c,d,(PANEL if FULL else PAINT)*rnd(.93,1.),nrm)
        q,r=rows[i],rows[i+1]
        z0=max(248,q[0].z);z1=max(248,r[0].z)
        for k,s in ((0,1),(-1,-1)):
            a,b=q[k],r[k]
            qa=V(a.x,s*min(abs(a.y),210),z0)
            qb=V(b.x,s*min(abs(b.y),210),z1)
            if (a-qa).length()>.1:
                quad(a,b,qb,qa,HATCH,Y*(-s))
        quad(V(q[0].x,min(210,q[0].y),z0),V(q[0].x,-min(210,q[0].y),z0),V(r[0].x,-min(210,r[0].y),z1),V(r[0].x,min(210,r[0].y),z1),HATCH,-Z)
    face(rows[-1],EDGE,-X)
    if FULL:
        # Underside service covers, hydraulic housings and rear jump lights.
        for s in S:
            for x in (-718,-855,-990):
                box((x,s*171,243),(114,17,11),HATCH,1.12)
                panel((x,s*174,236.8),X*85,Y*13,EDGE.uv('vent'),-Z)
            pipe([(-687,159*s,238),(-892,159*s,238),(-1032,159*s,238),(-1186,159*s,270)],3.65,STEEL,8)
            box((-694,187*s,161),(19,22,171),HATCH,1.73)
            for z,m in ((196,REDNAV),(163,paint('1e4b37',.27,.1))):
                cylinder((-704,s*187,z),(-711,s*187,z),11.4,BLACK,10)
                cylinder((-711,s*187,z),(-714,s*187,z),8.6,m,12)
            box((-689,s*169,243),(27,81,18),PANEL,2.4)
            bar((-682,179*s,224),(-684,133*s,247),22,14,EDGE,1)
            for x in (-1135,-1271,-1460):
                k=-x
                z=261 if k==1135 else (284 if k==1271 else 318)
                with frame((x,53*s,z),Y,10.5):
                    box(O,(121,84,6),HATCH,.85)
                    panel((0,0,-3.3),X*112,Y*78,PANEL,-Z)
                    for dx in S:box((dx*32,19*s,-4),(14,7,5),EDGE)
            for x in (-634,-479,-321,-177):
                box((x,163*s,153),(14,14,132),HATCH,1)
                bar((x,163*s,205),(x,103*s,243),14,12,EDGE)
        for x in (-769,-918):
            box((x,0,245),(119,271,6),EDGE,1.4)
            panel((x,0,241.7),Y*262,X*111,PANEL.uv('flap'),-Z)
            for y in (-93,0,93):box((x,y,240),(108,5,7),HATCH)
        label((-683,0,267),Y*139,Z*22,'warning',WHITE*.74)
        for y in range(-184,188,23):
            box((-1054,y,-94),(8,17,17),STEEL,.98)
    if FULL:
        for s in S:
            for i in (1,4,7):
                x,w,z,h,ae=stations[i]
                c=V(x,w*s,z+27)
                cylinder(c-Y*s*5,c+Y*s*5,10,EDGE,10)
                disk(c+Y*s*5.2,Y*s,8,GLOSS,10)
        round_light((-1790,0,401),-X,8.5,WHITENAV,DARK,10)
    # Fixed ramp with its actual hinge and lip matching the interior mesh.
    with frame((-670,0,0),Y,-degrees(atan2(80,380))):
        length=hypot(80,380)
        box((-length*.5,0,-17),(length,429,33),BELLY,3.8 if FULL else 0)
        for s in S:
            box((-length*.5,206*s,-2),(length-5,13,18),EDGE)
            if FULL:
                label((-length*.5,s*206,7.2),X*366,Y*11,'stripe',WHITE*.85)
                for y in (28,85,169):
                    box((-length*.5,y*s,-34),(length-17,13,7),EDGE)
            panel((-length*.5,s*99,0),X*(length-6),Y*190,STEEL.uv('ramp'),Z)
            panel((-length*.5,s*104,.15),X*(length-9),Y*4,STRIPE,Z)
        label((-length+13,0,.3),-Y*303,-X*19,'stripe',WHITE*.84)
    for s in S:
        a=V(-656,s*201,217);b=V(-981,s*176,-59);d=(b-a).unit()
        cylinder(a,a+d*210,9,HATCH,9 if FULL else 5)
        cylinder(a+d*208,b,6.41,SHINE,9 if FULL else 5)
        cylinder(b-Y*10,b+Y*10,12,STEEL,10)
        cylinder((-660,211*s,235),(-807,212*s,-28),2.7,DARK,6)
def undercarriage():
    for s in S:
        # Blended fairing over the main landing gear.
        rows=[]
        for x,y,z,ry,rz in ((-787,213,74,14,17),(-704,230,51,46,71),(-577,236,38,72,97),(-423,244,27,83,115),(161,244,27,83,115),(308,238,30,74,103),(529,228,48,53,79),(691,218,65,21,35),(727,212,83,11,18)):
            n=16 if FULL else 10
            rows.append([V(x,s*(y+ry*sp(cos(tau*j/n),.7)),z+rz*sp(sin(tau*j/n),.76)) for j in range(n)])
        skin(rows,lambda i,j: PANEL if FULL and (i+j)%3 and j<10 else BELLY,smooth=True)
        if FULL:
            for x in (-328,-111,103):
                box((x,230*s,-80),(208,128,16),EDGE,2.8)
                panel((x,230*s,-88.5),X*202,Y*122,PANEL,-Z)
                for dx in S:box((x+82*dx,283*s,-83),(17,25,15),HATCH)
            for x in (-341,-98,135):
                label((x,327.5*s,29),X*134*s,Z*39,'vent',HATCH)
            for x in (-602,213):
                round_light((x,s*(298 if x<0 else 324),44),Y*s,12.41,GLOSS,EDGE,10)
            label((32,327.6*s,72),X*68*s,Z*16,'step',WHITE*.79)
            # Angled infrared countermeasure boxes near the belly.
            for x in (-591,362):
                with frame((x,286*s,-7),X,-s*27):
                    box(O,(69,29,39),HATCH,3.1)
                    panel((0,14.7*s,0),X*58,Z*31,EDGE.uv('perforate'),Y*s)
def airfoil(t):
    return max(0.,2.95*sqrt(max(t,0))*(1-t)*(1-.32*t))
def wingpos(y,t,face=1,tail=False):
    a=abs(y)
    if tail:
        lead=-1280-(a/749)*379
        chord=462-a*.373
        z=1014+a*.022
        thickness=39-a*.035
    else:
        f=sat((a-154)/1785)
        lead=512-760*f
        chord=774-524*f
        z=352-79*f+31*f*f
        thickness=66-51*f
    return V(lead-chord*t,y,z+thickness*(face*airfoil(t)*.77+.22*sin(t*pi)+.031*face))
def surfaces(tail=False):
    for s in S:
        if tail:span=[0,151,341,554,749]
        elif FULL:span=[96,212,321,489,607,816,984,1191,1380,1578,1764,1899,1940]
        else:span=[96,346,816,1191,1578,1940]
        ts=[0,.035,.092,.17,.33,.51,.64,.69,.76,.9,1] if FULL else [0,.11,.41,.69,1]
        rows=[]
        for y in span:
            rows.append([wingpos(y*s,t,1,tail) for t in ts]+[wingpos(y*s,t,-1,tail) for t in reversed(ts)])
        m=len(ts)
        def surface(i,j):
            idx=min(j,2*m-2-j)
            if idx<0:return EDGE
            if idx==0:return EDGE if j>m else METAL
            if idx>=m-3:
                return PANEL.uv('flap') if FULL else PAINT
            if j>=m:return BELLY*rnd(.95,1.07)
            return PANEL*rnd(.92,1.07) if FULL else PAINT
        skin(rows,surface,True,True)
        if not FULL:continue
        for sign in S:
            for t in ((.1,.69,.897) if not tail else (.14,.68)):
                pipe([wingpos(y*s,t,sign,tail)+Z*sign*1.1 for y in span],1.46,EDGE,5)
        if tail:
            for y in (222,484,673):
                p=wingpos(y*s,.91,1,True)
                box(p,(54,7,7),EDGE)
        else:
            for y in (369,769,1031,1355,1638,1818):
                p=wingpos(s*y,.81,-1)
                with frame(p):
                    sections=[]
                    for x,r,z in ((96,5,1),(41,19,-2),(-23,24,-3),(-104,16,-7),(-156,3,-8)):
                        sections.append([(x,r*cos(j*tau/10),z+r*.74*sin(j*tau/10)) for j in range(10)])
                    skin(sections,BELLY,True)
            for y in (328,904,1460,1734):
                p=wingpos(y*s,.46,1)
                label(p+Z*3.5,Y*67,-X*39,'step',WHITE*.87,n=Z)
            pos=wingpos(s*1558,.37,1)
            disk(pos+Z*5,Z,72,WHITE.uv('roundel')*.82,28,ref=Y)
            # Wingtip fence with a split anti-collision lens.
            pt=wingpos(s*1939,.045,1)
            shape=[pt+V(0,0,-7),pt+V(-184,0,-7),pt+V(-182,41*s,108),pt+V(-94,42*s,117)]
            prism(shape,Y*s*9,EDGE)
            lamp=GRNNAV if s>0 else REDNAV
            cylinder(pt+Y*11*s,pt+Y*18*s,10,lamp,10)
            cylinder(pt,pt-X*35,9,lamp,9)
            round_light(wingpos(s*1935,.97,1),-X,6.8,WHITENAV,DARK,8)
    if not tail and FULL:
        # Wing centre-body fairing.
        sphere((36,0,374),(568,251,73),DORSAL,30,10)
        round_light((69,0,446),Z,7.4,REDNAV,EDGE,11)
def tailfin():
    # Swept vertical stabilizer and anti-flutter fairings.
    rows=[]
    layout=[(333,-708,-1674,74),(411,-861,-1716,69),(490,-1016,-1732,62),(761,-1255,-1768,48),(959,-1377,-1787,36),(1036,-1431,-1792,24),(1067,-1491,-1788,18)]
    ts=(0,.06,.24,.52,.76,.9,1)
    for z,a,b,w in layout:
        rows.append([V(mix(a,b,t),s*w*(airfoil(t)+.048),z) for s in S for t in (ts if s<0 else tuple(reversed(ts)))])
    skin(rows,lambda i,j:EDGE if j in (0,6,12,13) else (PANEL if FULL else PAINT),True)
    if FULL:
        for s in S:
            for t in (.72,.94):
                pipe([V(mix(a,b,t),s*w*(airfoil(t)+.064),z) for z,a,b,w in layout],2.08,HATCH,6)
            # Code panel follows the taper to sit clear of the rudder skin.
            def mark(u,v):
                z=609+225*v
                for (z0,a,b,w),(z1,aa,bb,ww) in zip(layout,layout[1:]):
                    if z<=z1:
                        h=(z-z0)/(z1-z0)
                        t=.45+(.5-u)*s*.4
                        y=mix(w,ww,h)*(airfoil(t)+.048)+1.4
                        return V(mix(mix(a,aa,h),mix(b,bb,h),t),s*y,z)
            for i in range(6):
                for j in range(4):
                    uv=[(i/6,j/4),((i+1)/6,j/4),((i+1)/6,(j+1)/4),(i/6,(j+1)/4)]
                    face([mark(u,v) for u,v in uv],WHITE.uv('tail')*.76,Y*s,[(u,1-v) for u,v in uv])
            for z,w in ((925,41),(935,40)):
                bar((-1742,w*s,z),(-1385,w*s,z),5,7,STRIPE if z==925 else EDGE)
        sphere((-1577,0,1017),(244,62,54),DORSAL,18,7)
        round_light((-1657,0,1065),Z,8,WHITENAV,EDGE,9)
def nacelle(x,y,z,r):
    n=28 if FULL else 12
    s=1 if y>0 else -1
    with frame((x,y,z)):
        # Pylon blended from engine casing into the undersurface of the wing.
        dy=wingpos(y,.34,-1).z-z
        shape=[V(-r*.57,-29,r*.68),V(-r*3.59,-29,r*.49),V(-r*4.52,-29,dy+24),V(-r*1.8,-29,dy+55)]
        prism(shape,Y*58,HATCH)
        if FULL:
            for side in S:
                bar((-r*1.14,31*side,r*.81),(-r*2.7,31*side,dy+34),7,8,EDGE)
        # Main nacelle and cold bypass lip.
        if FULL:
            profile=[(-3.3,.73,HATCH),(-3.17,.77,STEEL),(-3.02,.82,PANEL),(-2.41,.94,PAINT),(-1.6,1.01,PANEL),(-.74,1.035,PAINT),(-.25,1.01,METAL),(-.08,.97,SHINE),(0,.91,METAL),(-.03,.86,EDGE),(-.18,.82,DARK),(-.64,.8)]
        else:
            profile=[(-3.3,.73,BELLY),(-2,.96,PAINT),(-.23,1.01,METAL),(0,.88,DARK),(-.49,.78)]
        lathe(O,X,[(a*r,b*r,*m) for a,b,*m in profile],PAINT,n,False)
        cylinder((-r*.71,0,0),(-r*.66,0,0),r*.82,BLACK*.54,n)
        if FULL:
            for i in range(26):
                t=i*tau/26
                a=Y*cos(t)+Z*sin(t);b=Y*cos(t+.13)+Z*sin(t+.13)
                aa=Y*cos(t+.175)+Z*sin(t+.175);bb=Y*cos(t+.315)+Z*sin(t+.315)
                p=V(-r*.58,0,0)
                quad(p+a*r*.22,p+b*r*.8,p+bb*r*.8-X*7,p+aa*r*.22-X*5,CAST*rnd(.75,1.07),X)
        lathe(O,X,[(-r*.67,r*.24),(-r*.47,r*.21),(-r*.32,r*.12),(-r*.24,r*.031)],HATCH,15 if FULL else 7)
        cylinder((-r*3.25,0,0),(-r*3.28,0,0),r*.72,SHADOW,n)
        lathe(O,-X,[(r*2.98,r*.55,EDGE),(r*3.42,r*.51,STEEL),(r*3.73,r*.43,HATCH),(r*3.8,r*.4,DARK),(r*3.7,r*.35)],EDGE,n,False)
        cylinder((-r*3.48,0,0),(-r*3.63,0,0),r*.38,BLACK,n)
        cylinder((-r*3.58,0,0),(-r*4,0,0),r*.24,CAST,n,r2=r*.04)
        if FULL:
            for dx,rad in ((-.42,1.03),(-1.22,1.033),(-2.58,.93)):
                cylinder((dx*r-1,0,0),(dx*r+1,0,0),r*rad,EDGE,n,cap=False)
            for side in S:
                label((-r*.75,r*1.042*side,0),X*r*.65*side,Z*r*.33,'intake',WHITE*.79)
                label((-r*1.97,r*.994*side,0),X*r*.58*side,Z*r*.24,'code',WHITE*.74)
                box((-r*1.35,r*.98*side,r*.27),(r*.44,7,7),EDGE,1)
            p=V(-r*1.46,0,-r*1.006)
            bar(p-X*r*1.21,p+X*r*.71,23,11,HATCH,2)
            for j in range(5):box(p-X*(r*j*.24)-Z*6,(9,19,3),PANEL)
def make(full=True):
    global FULL
    FULL=full
    m=begin('Plane' if full else 'PlaneLow',161)
    hull();cockpit();aft();undercarriage();surfaces();tailfin();surfaces(True)
    for s in S:
        nacelle(511,604*s,134,116)
        nacelle(226,1186*s,120,105)
    save(30 if full else 18,94,.36)
def preview():
    opts=dict(size=(1140,700),fov=41,samples=2,sky=(.56,.64,.78),sun=(2.25,2.18,1.98),dir=(.66,-.81,.81))
    view('plane',['Plane'],(3020,-4240,1730),(-130,0,170),**opts)
    opts['dir']=(-.51,.71,.86)
    view('planeaft',['Plane'],(-3330,3527,-1094),(-120,0,211),**opts)
    view('planejump',['Plane'],(-2080,130,-328),(-690,0,130),fov=79,size=(1080,620),samples=2)
    view('planenose',['Plane'],(2133,-1748,721),(891,0,190),fov=48,size=(1000,620),samples=2)
    view('planelow',['PlaneLow'],(3020,-4240,1730),(-130,0,170),fov=41,size=(850,510))
if __name__=='__main__':
    if 'look' not in sys.argv:make(True);make(False)
    if 'save' not in sys.argv:preview()
