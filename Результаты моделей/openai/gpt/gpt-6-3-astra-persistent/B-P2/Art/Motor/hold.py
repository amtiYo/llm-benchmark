"""Interior of the D-76 heavy airlifter, with a lowered aft jump ramp."""
from forge import *
from look import view
import sys
BAY = 85.
CROSS=[(222,0),(237,34),(237,203),(223,234),(192,276),(143,313),(88,342),(0,350)]
GLAZED=(1,5,8,11,14)
FRAME=paint('626f6f',.55,.25)
FLANGE=paint('7c8984',.51,.19)
SHELL=paint('4d5959',.61,.14)
PADDING=paint('8e9388',.8,.02,0,.92,'quilt')
DECK=paint('7c8280',.62,.31,0,.82,'floor')
DECKR=paint('a0a397',.55,.41,0,.77,'ramp')
REDWEB=paint('aa432e',.82,.01,0,1,'web')
WEB=paint('7c785b',.85,0,0,1,'tape')
ROPE=paint('827b61',.86,0,0,.89)
CANVAS=paint('8a8864',.86,0,0,.94,'cargo')
BAG=paint('544f40',.82,0,0,1,'cargo')
IVORY=paint('c9bf99',.56,.04)
MARK=paint('d49a32',.53,.1)
REDLAMP=paint('ff2a12',.41,.03,14,.04)
WHITELED=paint('ffe6bd',.38,0,7,.05)
COLDLED=paint('b9dedf',.37,0,5,.05)
LABEL=WHITE*.9
def deck():
    box((0,0,-8),(1360,460,14),BLACK,omit=(-1,1,-2,2,-3))
    # Aft-to-forward deck modules. The roller tracks and strap rails are recessed.
    for i in range(16):
        x=(i-7.5)*BAY
        for sign in S:
            for y,width in ((33,65),(120,72),(198,53)):
                c=V(x,sign*y,0)
                panel(c,-Y*(width-.8),-X*(BAY-.85),DECK*rnd(.9,1.08),Z)
            for y,width,key in ((74.5,17,'roller'),(164,14,'rail')):
                c=V(x,sign*y,-.31)
                panel(c,X*(BAY-.55),Y*width,BRIGHT.uv(key),Z)
                for side in S:
                    box(c+Y*(width*.467*side)+Z*.13,(BAY-.65,1.38,1.1),STEEL*.93,omit=(-1,1,-3))
            box((x,sign*.59,-.34),(84.4,1.1,.76),STEEL*.7,omit=(-1,1,-3,-2,2))
            # Deck tie points.
            for y in (28,128):
                p=V(x+29,(y+rnd(-.3,.3))*sign,.08)
                stamp(p,Z,5.3,DARK,10)
                stamp(p+Z*.07,Z,4.35,BLACK,10)
                ring(p+Z*.14,Z,3.8,2.4,.28,STEEL,8)
                box(p+Z*.27,(2,6,.45),BRIGHT*.79,omit=(-1,1,-3))
            if i%2==1 and i<14:
                label((x,sign*10,.03),-Y*9,-X*17,'arrow',LABEL)
            panel((x,sign*104,.091),X*82.4,Y*3.4,MARK*rnd(.83,.96),Z)
            if i%2==0:
                panel((x,sign*99,.09),X*16,Y*1.1,IVORY*.77,Z)
        if i in (0,7,12):
            label((x-21,0,.1),-Y*92,-X*10,'stripe',LABEL)
    label((-597,0,.1),-Y*109,-X*17,'warning',LABEL)
    for s in S:
        for i in range(9):
            c=V(-670+i*149,s*218,3)
            box(c+X*69,(143,9,7),FRAME,.9,omit=(-3,))
            box(c+X*69+Z*3.6,(123,3,1),MARK*.8,omit=(-3,))
def port(x,s,z=155):
    p=V(x,237*s,z);u=X*(-s);v=Z;n=Y*(-s)
    # Radial fan of quads connecting the circular opening to a square edge.
    outer=[];inner=[]
    for i in range(24):
        a=i*tau/24;dx,dy=cos(a),sin(a)
        q=max(abs(dx),abs(dy))
        outer.append(p+(u*dx+v*dy)*(36/q))
        inner.append(p+(u*dx+v*dy)*22)
    for i in range(24):
        j=(i+1)%24
        quad(outer[i],outer[j],inner[j],inner[i],SHELL,n)
        a,b=inner[i],inner[j]
        quad(a,b,b-n*29,a-n*29,FRAME,(p-(a+b)*.5).unit())
    for y,r,t,d,m in ((0,31,21.5,2.5,DARK),(1.5,29,23.5,2.3,FLANGE),(2.6,24,21,2.4,RUBBER),(3,21.5,20.2,1.4,STEEL)):
        ring(p+n*y,n,r,t,d,m,24)
    for i in range(10):
        a=i*tau/10
        stamp(p+n*2.85+(u*cos(a)+v*sin(a))*26,n,.89,DARK,6)
    for sg in S:
        panel(p+X*sg*39.25,X*6.5,Z*72,SHELL,n)
    for zz,hh in ((76.5,85),(197,12)):
        panel((x,s*237,zz),X*85,Z*hh,PADDING,n)
    label(p+Z*34+n*.15,u*26,Z*6,'exit',LABEL)
def outer():
    # Shadow-casting exterior skin. Preserve the portholes, open deck and aft bay.
    for s in S:
        cross=[(233,-10),(252,29),(252,209),(239,244),(206,288),(152,329),(91,357),(0,366)]
        for j,((y,z),(yy,zz)) in enumerate(zip(cross,cross[1:])):
            n=V(0,(zz-z)*s,y-yy).unit()
            a=V(0,s*y,z);b=V(0,s*yy,zz)
            if j!=1:
                quad(a-X*686,a+X*697,b+X*697,b-X*686,SHELL,n)
                continue
            for i in range(16):
                x=(i-7.5)*85
                if i not in GLAZED:
                    panel((x,252*s,119),X*85,Z*180,SHELL,n)
                    continue
                p=V(x,252*s,155)
                outer=[];inner=[]
                for k in range(24):
                    dx=cos(tau*k/24);dz=sin(tau*k/24)
                    d=X*dx+Z*dz
                    outer.append(p+d*(42.5/max(abs(dx),abs(dz))))
                    inner.append(p+d*22)
                for k in range(24):
                    u=(k+1)%24
                    quad(outer[k],outer[u],inner[u],inner[k],SHELL,n)
                panel((x,252*s,70.75),X*85,Z*83.5,SHELL,n)
                panel((x,252*s,203.25),X*85,Z*11.5,SHELL,n)
            panel((-683,252*s,119),X*6,Z*180,SHELL,n)
            panel((688.5,252*s,119),X*17,Z*180,SHELL,n)
    panel((692,0,180),Y*506,Z*390,SHELL,X)
    panel((0,0,-13),X*1384,Y*475,SHELL,-Z)
def structure():
    for s in S:
        # Thermal blankets between exterior stiffeners.
        for i in range(16):
            c=(i-7.5)*BAY
            for j,((y,z),(yy,zz)) in enumerate(zip(CROSS,CROSS[1:])):
                dy=(yy-y)*s;dz=zz-z
                n=V(0,-dz*s,dy*s).unit()
                p=V(c,(y+yy)*.5*s,(z+zz)*.5)
                if j==1:
                    if i in GLAZED:port(c,s);continue
                    panel(p-Z*42.25,-X*s*85,Z*84.5,PADDING*rnd(.82,1.05),n)
                    panel(p+Z*42.25,-X*s*85,Z*84.5,PADDING*rnd(.9,1.12),n)
                else:
                    t=V(0,dy,dz)
                    panel(p,-X*s*85,t,(PADDING if j else FRAME*.8)*rnd(.93,1.04),n)
                    if j>=2:
                        panel(p+t*.45+n*1.3,X*85,t.unit()*2.9,FRAME*.8,n)
        # Riveted ribs with separate flange faces, inner lip and intermittent gussets.
        for i in range(17):
            x=(i-8)*BAY
            deep=11 if i%4==0 else 7
            width=11 if i%4==0 else 6
            points=[V(x,s*y,z) for y,z in CROSS]
            inn=[]
            for j,a in enumerate(points):
                v=(points[min(j+1,len(points)-1)]-points[max(0,j-1)]).unit()
                inn.append(a+V(0,-v.z*s,v.y*s)*deep)
            inn[-1]=V(x,0,350-deep)
            for j in range(len(points)-1):
                a,b=points[j:j+2];u,v=inn[j:j+2]
                n=((u-a)+(v-b)).unit()
                for sign in S:
                    h=X*(width*.5*sign)
                    quad(a+h,b+h,v+h,u+h,FRAME*.78,X*sign)
                shift=X*width*.61
                quad(u-shift,u+shift,v+shift,v-shift,FLANGE,n)
                mid=(u+v)*.5
                if j>1 or i%2==0:
                    stamp(mid+n*.42,n,.89,DARK,6)
                if j in (1,4) and i not in (0,16):
                    p=mid+n*1.25
                    t=(v-u).unit()
                    panel(p,X*(width+2),t*11,FRAME*.93,n)
                    for sg in S:stamp(p+t*3.3*sg+n*.13,n,.8,BRIGHT*.78,6)
        for z,y,r,mat in ((22,221,2.4,FRAME),(39,225,2.2,DARK),(202,218,2.9,STEEL),(208,217,1.9,BLACK),(222,212,1.35,CHALK*.57),(231,205,1.1,MARK*.86),(239,200,2,DARK),(256,174,6.3,CABLE),(263,166,4.3,STEEL*.79),(300,112,4.1,CABLE),(316,80,2.3,IVORY*.66),(327,69,2.35,DARK),(329,57,1.42,CABLE)):
            cylinder((-670,y*s,z),(670,y*s,z),r,mat,9,cap=False)
            if r>2.5:
                for i in range(16):
                    x=-639+i*85
                    cylinder((x-2,s*y,z),(x+2,s*y,z),r+.7,BRIGHT*.81 if i%3 else MARK,8,cap=False)
        # Retaining cable brackets, hanging supply cable loops and tie downs.
        for i in range(16):
            x=(i-7.5)*85
            bar((x,182*s,247),(x,156*s,276),5,4,FRAME,up=X)
            bar((x,121*s,298),(x,105*s,310),6,4,DARK,up=X)
            if i%2:
                pipe([(x-40,210*s,224),(x-25,207*s,218),(x,208*s,214),(x+23,209*s,215),(x+40,207*s,223)],1.26,CABLE,5)
            if i%3==0:
                pipe([(x+20,173*s,257),(x+18,172*s,243),(x+10,176*s,238),(x+4,188*s,235),(x+4,207*s,230)],1.5,BLACK,6)
                cylinder((x+4,204*s,231),(x+4,208*s,231),2.3,BRASS,8)
        # Center cable winch and grab rails.
        box((0,22*s,333),(1356,8,12),DARK,1.2)
        box((0,22*s,326),(1352,13,3.2),FRAME,1)
        for i in range(17):
            x=(i-8)*85
            box((x,22*s,330),(9,17,13),STEEL*.75)
            bolt((x,22*s,323),-Z,1.4)
        cylinder((-635,138*s,227),(566,138*s,227),1.85,BRIGHT,10)
        for x in range(-590,520,170):
            bar((x,138*s,226),(x,158*s,281),4.5,3.9,SHELL,up=X)
            cylinder((x-3,138*s,227),(x+3,138*s,227),3.7,STEEL,8)
        for i in range(8):
            x=-485+i*65
            with frame((x,138*s,227),X,rnd(-6,6)):
                box((0,0,-5),(5.4,3.6,13),WEB)
                pipe([(-2,0,-9),(-7,0,-17),(-6,0,-21),(6,0,-21),(7,0,-17),(2,0,-9)],.81,STEEL,6)
                cylinder((-6.7,0,-21),(6.7,0,-21),1.43,RUBBER,7)
                box((0,0,-5),(6,4,3),DARK)
    for i in range(8):
        x=-595+i*170
        box((x,0,331),(85,31,14),FRAME,.95)
        panel((x,0,323.84),X*74,Y*24,DARK,-Z)
        for y in (-7.7,0,7.7):
            box((x,y,323),(69,1.25,1.4),STEEL*.83,omit=(-1,1,3))
def lamp(x,s,m):
    p=V(x,117*s,281)
    with frame(p,X,-s*27):
        for dx in S:
            box((dx*32,0,13),(4,7,21),SHELL,omit=(3,))
        box((0,0,4),(81,16,9),DARK,1.4)
        box((0,0,-.2),(74,13.3,3),STEEL,.74)
        if m is not None:box((0,0,-1.7),(68,11,3.7),m,1.5,edge=.82)
        for t in range(-3,4):
            box((t*10.4,0,-3.9),(1.1,13,1),DARK,omit=(3,))
        for side in S:
            box((0,5.8*side,-3.8),(71,1,.9),STEEL*.78,omit=(3,))
def lights(articulated=False):
    for s in S:
        for i,x in enumerate((-594,-255,85,425)):
            warning=None if articulated else REDLAMP
            lamp(x,s,warning if i in (0,2) else (COLDLED if i==1 else WHITELED))
        for x in range(-605,650,170):
            box((x,213*s,19),(31,6,9),DARK,.81)
            box((x,209*s,19),(23,3,4.3),paint('ffa643',.34,0,2.7,.1),omit=(s*2,))
def seat(x,s):
    p=V(x,0,0)
    with frame(p,axes=(X,Y*s,Z)):
        box((0,183,40.5),(60,46,6.8),REDWEB*rnd(.88,1.1),2.3)
        box((0,180,44.22),(57,37,.58),REDWEB*1.08,omit=(-3,))
        # Tensioned webbing backrests with black restraint buckles.
        for side in S:
            box((side*25,184,39),(3,48,3),FRAME)
        for j in range(-2,3):
            y=208+.13*abs(j)
            panel((j*11.7,y,81),X*7.7,Z*83,REDWEB*rnd(.81,1.1),-Y)
            panel((j*11.7,y+.1,81),X*7.7,Z*83,REDWEB*.8,Y)
        for j in range(4):
            box((0,207,48+j*20),(56,1.25,9.3),REDWEB*rnd(.88,1.09),omit=(1,-1,2))
        for sign in S:
            a=V(sign*20,206,117)
            b=V(sign*17,198,84)
            c=V(sign*20,201,57)
            bar(a,b,5.6,1.7,WEB,up=Y)
            bar(b,c,5.6,1.7,WEB,up=Y)
            box(b,(6.8,2.9,6.2),DARK)
            box(b-Y*1.7,(4.9,.8,3.3),STEEL)
            # Lap belts lie on the seat, overlapping slightly.
            bar((sign*27,199,46),(sign*rnd(3,10),rnd(167,178),46),4.85,1.27,WEB)
            box((sign*7,173,46.6),(5.8,4.9,1.95),DARK)
            box((sign*7,173,47.55),(3.3,3,.54),BRIGHT*.76)
        if x%2:
            cylinder((30,162,38),(30,185,3),2.35,SHELL,7)
            box((30,185,2.9),(10,10,5),STEEL)
        cylinder((31,208,38),(31,209,127),1.65,STEEL,7)
        box((31,208,121),(5.5,5,8),FRAME)
def seats():
    for s in S:
        for j in range(7):seat(-465+j*65,s)
        for y,z,r,m in ((161,37,2.62,STEEL),(205,36,2.3,DARK),(209,122,2.7,STEEL)):
            cylinder((-500,s*y,z),(-42,s*y,z),r,m,10)
        for x in (-494,-262,-46):
            cylinder((x,s*209,122),(x,s*229,143),1.92,DARK,7)
            box((x,s*226,142),(9,7,13),SHELL,.91)
        label((-271,s*214,171),-X*s*69,Z*36,'stencil',LABEL)
def crate(p,w,d,h,mat,tag=True):
    with frame(p):
        box((0,0,h*.48),(w,d,h*.96),mat,2.3)
        for z in (4,h-4):box((0,0,z),(w+2,d+2,5.6),mat*1.15,.85)
        for sg in S:
            for j in range(4):
                x=(j-1.5)*w*.215
                box((x,sg*(d*.5+.7),h*.49),(w*.082,1.8,h*.68),mat*1.19,omit=(sg*2,))
            for side in S:
                c=V(side*w*.35,sg*(d*.5+1.6),h-7)
                box(c,(6.4,2.1,11),DARK)
                box(c+Y*(1.3*sg),(4.5,1.1,5),STEEL*.84)
            box((sg*(w*.5+.7),0,h*.5),(1.8,d*.41,h*.31),BLACK)
            box((sg*(w*.5+2),0,h*.54),(2.3,d*.33,3.3),STEEL*.73)
        if tag:
            label((0,-d*.5-2,h*.46),-X*w*.26,Z*w*.12,'stripebox',LABEL)
            label((w*.5+1,0,h*.27),-Y*d*.45,Z*d*.14,'serial',LABEL)
def pallet(x,s):
    with frame((x,184*s,0),axes=(X,Y*s,Z)):
        box((0,0,5),(132,79,9),FRAME,1.5)
        for a in range(-3,4):
            box((a*18.5,0,8),(13.8,80,6),STEEL*.71,omit=(-3,))
        for i in S:crate((i*31.7,0,11),60,68,42,SHELL*.88,False)
        box((0,1,81),(121,69,53),CANVAS,6.8)
        for sign in S:
            box((sign*30,0,121),(58,68,33),CANVAS*rnd(.72,.93),5.2)
        # Stacked palletized freight, with crossed cargo webbing and tension clips.
        for i in range(-2,3):
            dx=i*25.2
            bar((dx,-39.4,9),(dx,-36,131),4.7,1.2,WEB*1.16,up=Y)
            bar((dx,-36,131),(dx,-26,139),4.7,1.3,WEB*1.16,up=Y)
            bar((dx,-26,139),(dx,29,139),4.7,1.3,WEB*1.16)
            box((dx,-40,49),(6.5,3,12),STEEL)
            box((dx,-41.8,48),(4.3,1.4,6),DARK)
        for i in range(4):
            z=28+i*29
            box((0,-40,z),(124,1.4,3.7),WEB*.92)
            for sign in S:box((sign*62,0,z),(1.4,79,3.7),WEB*.92)
        for i in range(-2,2):
            dx=i*25.2
            for j in range(3):
                z=28+j*29
                x2=dx+25.2
                if (i+j)%2:pipe([(dx,-41,z),(x2,-41,z+29)],.65,ROPE,4)
                else:pipe([(dx,-41,z+29),(x2,-41,z)],.65,ROPE,4)
        for i in S:
            bar((i*63,-35,7),(i*61,-30,129),6,1.2,WEB,up=X)
            bar((i*63,26,7),(i*61,26,129),6,1.2,WEB,up=X)
        label((62.5,0,75),-Y*31,Z*16,'stripebox',LABEL)
        label((13,-42,96),-X*20,Z*10.7,'stripebox',LABEL)
def equipment(x,s,z,small=False):
    with frame((x,207*s,z),axes=(X,Y*s,Z)):
        box((0,11,0),(64,22,57),SHELL,1.55)
        box((0,-1,0),(61,4,50),DARK,.87)
        label((0,-3,3),-X*56,Z*38,'electronics',WHITE)
        for k in range(6):
            box((k*3.5-9,-3.6,-21),(2.4,1,1.6),GREEN if k in (0,1,3) else REDLAMP*.77,omit=(-1,1,2,-3,3))
        for sign in S:
            pipe([(sign*28,-3,-16),(sign*28,-8,-14),(sign*28,-8,14),(sign*28,-3,16)],1.08,CABLE,6)
            if not small:
                pipe([(sign*19,3,26),(sign*18,1,33),(sign*9,-1,36),(sign*6,1,49),(sign*6,16,55)],1.7,CABLE,6)
def bottle(x,s):
    with frame((x,207*s,0),axes=(X,Y*s,Z)):
        box((0,12,53),(24,9,69),FRAME)
        lathe((0,0,14),Z,[(0,8),(2,11),(54,11),(58,9),(60,4),(65,4)],RED,13)
        for z in (27,58):cylinder((0,0,z),(0,0,z+4),11.5,DARK,12,cap=False)
        cylinder((0,0,75),(0,0,85),3.6,BRASS,8)
        box((4,0,83),(15,5,3),BLACK)
        bar((-3,0,85),(11,0,89),4,2,RED)
        pipe([(0,2,79),(-10,1,81),(-17,0,73),(-17,-2,52),(-13,-3,32)],1.33,CABLE,7)
        label((0,-11,42.5),-X*11,Z*19,'caution',WHITE*.94)
def forward():
    # Forward pressure bulkhead and ladder to the flight deck.
    panel((679,0,178),Y*485,Z*356,SHELL,-X)
    for y in range(-202,210,44):
        box((673,y,160),(11,6,320),FRAME)
        if abs(y)>75:
            for z in (82,174,271):
                panel((678,y+21,z),Y*40,Z*82,PADDING,-X)
    for z in (30,245,287):
        box((666,0,z),(13,418,10),FLANGE,.95)
    box((654,12,117),(26,150,233),FRAME,3.4)
    box((640,12,111),(5,123,220),BLACK,1.5)
    box((637,12,109),(5.5,114,213),SHELL,2.1)
    for z in (47,143):
        panel((634,12,z),Y*90,Z*82,FRAME,-X)
    for s in S:
        box((632,12+s*49,111),(5.5,6,186),STEEL*.73,.7)
        for z in (34,94,176):
            box((625,12+s*52,z),(9,12,15),DARK,1)
            bolt((620,12+s*52,z),-X,1.9)
    cylinder((634,12,153),(629,12,153),20,RUBBER,20)
    cylinder((629,12,153),(627,12,153),16,GLASS,20)
    ring((626,12,153),X,18,15,2,STEEL,20)
    torus((625,12,88),X,16,1.7,RED,16,7)
    for i in range(3):
        t=i*tau/3
        cylinder((625,12,88),(625,12+16*cos(t),88+16*sin(t)),1.44,RED,7)
    cylinder((631,12,88),(621,12,88),4,STEEL,9)
    label((634,-20,62),Y*12,Z*24,'caution',LABEL)
    label((634,12,202),Y*58,Z*15,'exit',WHITE.m(glow=.42))
    for k in (-1,1):
        for yy in (112,155):
            cylinder((641,k*yy,8),(641,k*yy,292),2.8,STEEL,8)
        for h in range(15,295,26):
            cylinder((641,k*112,h),(641,k*155,h),2.1,STEEL,8)
        box((657,k*127,306),(16,81,56),DARK,2)
        label((649,k*127,306),Y*72,Z*39,'stencil',LABEL)
    box((635,0,250),(32,187,16),FRAME,2)
    label((619,0,250),Y*148,Z*14,'stripe',LABEL)
    for s in S:
        pallet(113,s)
        equipment(261,s,139)
        bottle(227,s)
        equipment(-34,s,165,True)
        bottle(-529,s)
        if s==1:
            pallet(462,s)
            crate((565,185,1),65,59,39,SHELL)
        else:
            for i in range(3):
                x=381+i*77
                crate((x,-182,2),74,65,41,FRAME*.83)
                if i!=1:crate((x,-182,45),69,60,37,SHELL*.92)
            equipment(453,s,160,True)
def rear(articulated=False):
    for s in S:
        with frame((-656,s*213,0),axes=(X,Y*s,Z)):
            box((0,0,115),(43,38,230),SHELL,3.5)
            box((20,-7,112),(9,33,224),FRAME,1.4)
            box((26,-8,110),(5,36,214),FLANGE,1.1)
            # One facing aft loadmaster, one facing the aisle.
            box((28,-6,182),(6,31,73),DARK,1.74)
            for z in (166,197):
                cylinder((31,-6,z),(36,-6,z),12.4,BLACK,12)
                if not articulated:
                    cylinder((36,-6,z),(39,-6,z),10.4,REDLAMP if z==197 else paint('1d4434',.23,.21),16,r2=9.6)
                box((36,-6,z+12),(12,26,2),FRAME,omit=(-3,))
            label((28.6,-8,133),-Y*31,Z*13,'exit',WHITE.m(glow=.43))
            label((28.6,-8,98),-Y*29,Z*28,'jump',LABEL)
            label((28.6,-8,55),-Y*16,Z*32,'caution',LABEL)
            box((0,-24,87),(20,9,150),DARK,1.3)
            label((0,-29,87),Z*143,-X*19,'stripe',LABEL,n=-Y)
            pipe([(25,-22,69),(34,-30,74),(37,-32,82),(37,-32,154),(33,-30,163),(25,-22,168)],2.3,STEEL,9)
            cylinder((37,-32,92),(37,-32,140),2.6,MARK,9,cap=False)
            for z in (20,219):
                box((4,-19,z),(52,36,25),FRAME,2.1)
                for y in (-26,-13,0):
                    bolt((30,y,z),X,1.93,STEEL)
            box((10,-4,243),(53,44,35),DARK,3.2)
            label((36.6,-4,244),-Y*37,Z*22,'serial',LABEL)
            if not articulated:
                # Ramp lanyards, hydraulic actuators, restraint hooks.
                a=V(1,-12,217);b=V(-325,-37,-59)
                d=(b-a).unit()
                cylinder(a,a+d*210,9,DARK,12)
                cylinder(a+d*20,a+d*183,9.5,FRAME,12,cap=False)
                cylinder(a+d*202,a+d*218,10,STEEL,12)
                cylinder(a+d*217,b,6.27,BRIGHT,12)
                cylinder(b-d*36,b,8.5,DARK,10)
                cylinder(b-Y*10,b+Y*10,12,STEEL,12)
                cylinder(a-Y*12,a+Y*12,15,STEEL,12)
                cylinder(a-Y*15,a-Y*11,7,DARK,8)
                pipe([a+X*8+Z*27,(-20,-14,165),(-34,-20,130),(-51,-25,119),(-78,-24,129),a+d*86],1.85,CABLE,7)
                cylinder((-5,0,248),(-148,2,-27),1.8,STEEL,7)
                cylinder((-5,0,257),(-148,3,-24),1.8,BRIGHT,7)
        box((-660,s*146,268),(50,130,38),FRAME,3)
        bar((-658,s*201,231),(-658,s*132,284),53,26,SHELL,2.3)
        label((-634,s*135,268),-Y*74,Z*23,'stripe',LABEL)
    box((-662,0,306),(48,238,96),SHELL,3.1)
    box((-630,0,274),(27,249,38),FRAME,2.4)
    label((-616,0,274),-Y*165,Z*26,'warning',LABEL)
    box((-660,0,250),(51,352,12),DARK,2.4)
    for y in (-142,-100,100,142):
        box((-628,y,244),(27,18,18),FRAME,1.1)
        bolt((-614,y,244),X,2.45)
    if articulated:return
    # Installed ramp. Play surface ends 80 cm below the deck, 380 aft.
    slope=degrees(atan2(80,380));length=hypot(80,380)
    with frame((-670,0,0),Y,-slope):
        box((-length*.5,0,-12),(length,429,22),DARK,3)
        for s in S:
            for i in range(5):
                x=-(i+.5)*length/5
                for y,w in ((35,68),(116,72),(184,51)):
                    panel((x,s*y,0),-Y*w,-X*(length/5-.89),DECKR*rnd(.81,.98),Z)
                label((x,s*74,.05),X*(length/5-.9),Y*9,'rail',STEEL)
                panel((x,s*104,.13),X*75,Y*3.4,MARK*.93,Z)
                if i in (1,3):label((x,s*11,.12),-Y*10,-X*21,'arrow',LABEL)
                for y in (137,178):
                    p=V(x+18,y*s,.14)
                    stamp(p,Z,5.2,DARK,8)
                    ring(p+Z*.23,Z,4,2.1,.39,STEEL,8)
            for y in (158,208):
                box((-length*.5,s*y,.3),(length-9,6,2.74),STEEL,omit=(-1,1,-3))
            box((-length*.5,211*s,5),(length-4,9,15),FRAME,1.33)
            for i in range(3):
                x=-65-i*129
                label((x,s*211,12.5),X*127,Y*8,'stripe',LABEL)
            for x in (-175,-333):
                box((x,182*s,9),(35,20,20),FRAME,2)
                bolt((x,172*s,8),Y*(-s),4.6)
        label((-length+13,0,.21),-Y*303,-X*19,'stripe',LABEL)
        for y in range(-195,215,34):
            box((-length+2,y,-8),(16,29,14),STEEL*.83,1.18)
    cylinder((-673,-214,-4),(-673,214,-4),5.72,DARK,11)
    for y in range(-192,205,32):
        cylinder((-673,y-9,-4),(-673,y+9,-4),6.2,STEEL,10,cap=False)
def make():
    m=begin('Hold',413)
    for fn in (deck,structure,lights,seats,forward,rear,outer):
        prev=len(m.i)
        fn()
        print(fn.__name__,(len(m.i)-prev)//3)
    save(38,39,.48)
def preview():
    illum=[]
    for x,c in [(-586,(5.3,.31,.16)),(-240,(2.43,3.2,3.9)),(96,(6.4,.47,.21)),(425,(3.2,2.7,2.1))]:
        for s in S:illum.append(((x,s*107,239),c,408))
    illum+=[((-711,0,142),(3.2,4.2,5.6),460)]
    opts=dict(fov=87,size=(1280,720),samples=2,sky=(.24,.34,.48),dir=(-.94,.28,.23),sun=(3.3,2.7,2.1),exposure=1.3,bg=(2.7,3.7,5.2),lights=illum)
    view('hold',['Hold'],(320,-25,166),(-680,0,68),**opts)
    view('mid',['Hold'],(-218,48,166),(-730,0,97),**opts)
    view('front',['Hold'],(-537,0,166),(310,0,98),**opts)
if __name__=='__main__':
    if 'look' not in sys.argv:make()
    if 'save' not in sys.argv:preview()
