"""Form lamp housings, recessed grilles, trims and separate bumper skins."""
from civic_cab import *

def front_strip(c,t,start,end,lo,hi,mat,depth=2.,n=8):
    patch(lambda u,f:c.front(t,u,f,depth),grid(start,end,n if c.full else max(2,n//2)),[lo,hi],mat,X*t)

def pressed(c,t,bottom,top,rows,mat,edge=OBSIDIAN,width=.031,depth=1.6):
    """Rounded trapezoid on a curved front surface. Positions are normalized."""
    n=X*t
    us=[-1.,-1.+width,-.64,-.28,0,.28,.64,1.-width,1.] if c.full else [-1.,-.91,0.,.91,1.]
    def span(q):return sampled(rows,q)[0]
    def fn(u,f):
        q=span(f)*u
        h=depth+(.61 if abs(u)>.991 or f<=bottom or f>=top else 0)
        return c.front(t,q,f,h)
    fs=[row[0] for row in rows]
    def var(i,j):
        return edge if i==0 or i==len(fs)-2 or j==0 or j==len(us)-2 else mat
    patch(fn,us,fs,var,n,uvfn=lambda u,f:(.5+.5*u,1.-((f-bottom)/(top-bottom))))

def bumper(c,t,base,top,mat,end=39.,depth=3.,rise=0):
    """Perimeter sweep with a protruding middle land, beveled edges and returns."""
    full=c.full
    rows=[(base,.29),(base+.044,depth*.81),((base+top)*.5,depth),
          (top-.028,depth*.91),(top,.61)] if full else [(base,.84),((base+top)*.5,depth),(top,1.)]
    pts=grid(-1.,1.,14 if full else 8)
    def fn(u,i):
        f,d=rows[i]
        p=c.front(t,u,f+rise*(1.-abs(u)**3),d)
        return p+Y*(d*abs(u)**3*u)
    def col(i,j):return mat*[.66,.94,1.,1.04][i] if full else mat
    patch(fn,pts,list(range(len(rows))),col,X*t)
    for s in S:
        def flank(d,i):
            f,k=rows[i]
            fade=.31+.69*(1.-d/end)**.5
            v=c.sidepoint(t*(c.x-d),f,s,k*fade)
            return v+X*t*k*max(0.,1.-d/14.)**2
        patch(flank,grid(0.,end,5 if full else 2),list(range(len(rows))),col,Y*s)
        if full:
            seam([flank(end,i) for i in range(len(rows))],.53,OBSIDIAN,Y*s)
    if full:
        patch(lambda u,i:fn(u,len(rows)-1)-Z*i+X*t*.32,pts,[0.,.88],OBSIDIAN,X*t)

def beams(c):
    k=c.k;full=c.full
    outlines=(
        ((.407,.78),(.533,.614),(.87,.64),(.974,.753),(.998,.946),(.955,.988),(.598,.95),(.426,.861)),
        ((.459,.74),(.565,.643),(.897,.68),(.996,.77),(.996,.972),(.807,.949),(.476,.889)),
        ((.544,.666),(.92,.671),(.983,.744),(.995,.946),(.916,.971),(.55,.936)),
        ((.496,.648),(.879,.631),(.99,.702),(.994,.938),(.754,.974),(.518,.887)))
    glare=POLY.uv('projector' if k==1 else 'halogen')
    reach=(18,23,19,23)[k]
    for s in S:
        harm=(c.hurt and s<0 or c.burnt)
        colour=BLANK.uv('matrix')*1.6 if harm else glare
        fn=lambda u,f:c.front(1,u*s,f,1.08+(.82 if not full else 0))
        stamp_panel(fn,outlines[k],V(1,.17*s,.19),colour,OBSIDIAN,.079)
        v=c.x
        skirt=((v-reach,.879),(v-3,.694),(v,.735),(v,.927),(v-reach*.85,.914))
        fn=lambda u,f:c.sidepoint(u,f,s,.93)
        stamp_panel(fn,skirt,Y*s,OBSIDIAN if harm else (GLOWWHITE if k==1 else GLOWAMBER),OBSIDIAN,.084)
        if full:
            a,b=(.744,.92) if k<2 else (.721,.93)
            quad(fn(c.x,a),fn(c.x,b),c.front(1,s*.967,b,1.08),c.front(1,s*.967,a,1.08),
                 OBSIDIAN if harm else GLOWAMBER,V(1,s,0).unit())
        if full:
            a=c.front(1,s*.61,.88,1.97)
            if harm:
                # The broken shell retains its black reflector bowls.
                for q in [.682,.853]:
                    center=c.front(1,q*s,.811,1.72)
                    normal=V(1,.17*s,.16).unit()
                    disk(center,normal,4.8,OBSIDIAN,10,ref=Y)
                    cylinder(center,center+normal*1.83,1.73,ROUGH,7,1.31)
                    bar(center-normal*.6,center+V(2,-s*4,-11),.68,.78,OBSIDIAN)
            else:
                seam([c.front(1,(.56+i*.097)*s,.909-i*.003,1.34) for i in range(5)],.69,CHROME,X)
                z=c.profile(c.axles[1]-27)[1]-7
                ellipse(c.side(c.axles[1]-25,z,s,.82),X*5.2,Z*1.8,GLOWAMBER,10,Y*s)

def fog(c,u,h,r,depth=3.,wide=False):
    for s in S:
        x=u*s
        pts=bevel_outline(u-.123,u+.121,h-.125,h+.127,.056,.077)
        stamp_panel(lambda q,f:c.front(1,q*s,f,depth),pts,X,BLANK,SKIRT,.122)
        n=V(1,u*u*s*.31,0).unit()
        p=c.front(1,x,h,depth+.53)
        if c.full:
            if wide:
                side=Z.cross(n).unit()
                bar(p-side*7,p+side*7,1.3,3.8,ALLOY,.61,up=Z)
                panel(p+n*.94,side*12,Z*2,GLOWWHITE,n)
            elif not c.burnt:
                cylinder(p-n*2.7,p,r+1.24,ROUGH,14)
                disk(p+n*.22,n,r,GLOWWHITE,14,ref=Y)
                torus(p+n*.23,n,r+.39,.51,SATIN,14,4,ref=Y)
        elif not c.burnt:disk(p,n,r,GLOWWHITE,7,ref=Y)

def nose(c):
    k=c.k;full=c.full
    beams(c)
    livery=SKIRT if k==3 else (c.paint if k<2 else c.trim)
    honey=WHITE.uv('matrix')*.77
    if k==0:
        bumper(c,1,.048,.566,livery,end=35,depth=2.3)
        pressed(c,1,.637,.929,[(.637,.20),(.66,.27),(.84,.411),(.907,.42),(.929,.36)],honey,SKIRT,.057,1.72)
        front_strip(c,1,-.324,.324,.780,.817,CHROME,2.38)
        pressed(c,1,.078,.426,[(.078,.46),(.107,.58),(.269,.508),(.401,.43),(.426,.349)],honey,OBSIDIAN,.084,3.61)
        if full:
            for f in (.159,.261,.332):
                w=.49-f*.39
                front_strip(c,1,-w,w,f,f+.029,SKIRT,4.7)
            front_strip(c,1,-.896,.896,.029,.074,SKIRT,1.51,12)
        fog(c,.758,.263,4.63,3.4)
        plate=.47;mark=.80
    elif k==1:
        bumper(c,1,.048,.542,livery,end=46,depth=2.51)
        pressed(c,1,.453,.934,[(.453,.322),(.483,.418),(.776,.494),(.913,.41),(.934,.366)],honey,CHROME*.9,.041,1.92)
        pressed(c,1,.066,.329,[(.066,.602),(.088,.633),(.297,.52),(.329,.46)],honey,SKIRT,.052,3.63)
        for i in range(4 if full else 2):
            f=.579+i*(.075 if full else .174);w=.395+.059*sin(i*.9)
            front_strip(c,1,-w,w,f,f+.024,SATIN,2.76)
        fog(c,.79,.274,4.38,3.57,True)
        plate=.43;mark=.748
        if full:
            front_strip(c,1,-.96,.96,.04,.074,SKIRT,1.6,14)
            front_strip(c,1,-.914,.914,.085,.103,SATIN,2.91,14)
            for s in S:
                seam([c.front(1,u*s,f,3.19)for u,f in ((.666,.165),(.843,.175),(.929,.291))],1.24,CHROME,X)
    else:
        bumper(c,1,.04,.46,livery,end=37,depth=3.41)
        pressed(c,1,.49,.95,[(.49,.409),(.516,.45),(.824,.53),(.926,.51),(.95,.43)],honey,
                SKIRT if k==3 else SATIN,.09,1.69)
        for i in range(4 if full else 2):
            f=.572+i*(.088 if full else .186);w=.395+i*.022
            front_strip(c,1,-w,w,f,f+.044,ROUGH if k==3 else ALLOY*.86,2.76)
        pressed(c,1,.101,.394,[(.101,.45),(.129,.491),(.358,.422),(.394,.386)],honey,DARKSTEEL,.065,4.44)
        fog(c,.772,.255,5.1,4.2)
        plate=.299;mark=.721
        if full:
            front_strip(c,1,-.79,.79,.012,.074,SKIRT,1.3,12)
            for q in S:
                box(c.front(1,.493*q,.168,4.31),(3,3,11),SKIRT,1.)
    reg(c.plate,c.front(1,0.,plate,6.42),X,full=full)
    size=8.32 if k<2 else 11.6
    if full:
        badge(c.front(1,.0,mark,3.9),X,size)
        for s in S:
            p=c.front(1,.606*s,.48,2.81)
            disk(p,X,1.18,ROUGH,9,ref=Y)
            if c.variant==2 and s<0:
                for u,v in ((.45,.971),(.421,.912),(.487,.693)):
                    angular_dark(c.front(1,s*u,v,2.11),X,2.21)
    else:ellipse(c.front(1,.0,mark,4.3),Y*size*.61,Z*size*.43,ALLOY,8,X)

def rear_lights(c):
    k=c.k;full=c.full
    for s in S:
        gone=c.burnt or (c.hurt and s>0)
        outline=(
            ((.503,.789),(.711,.642),(.903,.665),(.984,.739),(.998,.926),(.943,.975),(.619,.912)),
            ((.377,.748),(.516,.693),(.874,.681),(.993,.711),(.991,.914),(.858,.946),(.448,.877)),
            bevel_outline(.756,.979,.43,.965,.032,.048),
            bevel_outline(.822,.975,.36,.91,.032,.06))[k]
        bulbed=POLY.uv('rearcomb' if k in (0,2,3) else 'tailamp')
        fn=lambda u,f:c.front(-1,s*u,f,1.13 if full else 1.91)
        stamp_panel(fn,outline,-X,OBSIDIAN if gone else bulbed,SKIRT,.082)
        a=-c.x
        flank=(
            ((a,.7),(a+7,.657),(a+22,.765),(a+28,.948),(a+4,.927)),
            ((a,.712),(a+14,.711),(a+31,.827),(a+33,.927),(a,.906)),
            bevel_outline(a,a+14,.473,.943,2.9,.061),
            bevel_outline(a,a+11,.411,.898,2,.073))[k]
        stamp_panel(lambda x,f:c.sidepoint(x,f,s,1.08),flank,Y*s,OBSIDIAN if gone else GLOWTAIL,OBSIDIAN,.093)
        if full:
            low,high=(.736,.891) if k<2 else (.507,.89)
            quad(c.sidepoint(a,low,s,.98),c.sidepoint(a,high,s,.98),
                 fn(.96,high),fn(.96,low),OBSIDIAN if gone else GLOWTAIL,V(-1,s,0).unit())
            if gone:
                for q in (.71,.846):
                    p=c.front(-1,s*(.785 if k<2 else .877),q,1.63)
                    cylinder(p+X*2,p-X*.74,3.31,DARKSTEEL,8,2.81)
            elif k>=2:
                left=.82 if k==3 else .761
                for f in (.582,.723):
                    front_strip(c,-1,left*s,.969*s,f,f+.009,OBSIDIAN,1.81,3)
            else:
                for f in (.758,.832):
                    front_strip(c,-1,.662*s,.883*s,f,f+.012,paint('b7382e',.31,.24),1.76,3)
def tail(c):
    k=c.k;full=c.full
    rear_lights(c)
    t=-1
    if k<2:
        bumper(c,-1,.061,.398,c.paint,37. if k==0 else 52.,3.21)
        bumper(c,-1,.001,.131,SKIRT,31.,1.93)
        u=.456 if k==0 else .512
        recess=bevel_outline(-u,u,.429,.716,.11,.041)
        stamp_panel(lambda s,f:c.front(-1,s,f,1.06),recess,-X,c.paint*.796,c.paint*.91,.184)
        front_strip(c,-1,-u+.046,u-.046,.668,.699,SATIN if k==1 else PLASTIC,1.77)
        plate=.551;mark=.798
        if full:
            for s in S:
                fn=lambda u,f:c.front(-1,s*u,f,1.66)
                seam([fn(*p) for p in ((.695,.959),(.65,.801),(.636,.586),(.511,.398),(.0,.398))],.79,OBSIDIAN,-X)
                fn=lambda u,f:c.front(-1,s*u,f,3.71)
                stamp_panel(fn,bevel_outline(.658,.908,.189,.249,.036,.023),-X,GLOWTAIL,SKIRT,.11)
                disk(fn(.426,.307),-X,1.11,SKIRT,7,ref=Y)
            if k==1:
                front_strip(c,-1,-.67,.67,.364,.387,ALLOY,2.1,10)
                # Raised lip at the boot trailing edge.
                patch(lambda u,v:c.upper(-c.x+v,u,1.03),grid(-.822,.822,9),[.1,4.8],c.paint,Z)
    elif k==2:
        bumper(c,-1,.022,.291,SKIRT,30,4.4)
        plate=.161;mark=.684
        if full:
            a=-c.x
            for s in S:
                seam([c.front(-1,s*u,f,1.13) for u,f in ((.73,.989),(.726,.441),(.635,.345),(.0,.345))],1.12,OBSIDIAN,-X)
                box((a-2,s*49,58),(8,12,4),ROUGH,.83)
                panel((a-5.12,s*49,60.1),X*6,Y*9,WHITE.uv('step'),Z)
            box(c.front(-1,0,.859,2.31),(5.4,28,8),SKIRT,1.91)
            box(c.front(-1,0,.883,4.91),(1.6,23,2.61),ROUGH,.54)
    else:
        bumper(c,-1,.02,.266,SKIRT,38,5.2)
        plate=.456;mark=.77
        reg(c.plate,c.front(-1,.35,plate,3.02),-X,full=full)
    if k!=3:reg(c.plate,c.front(-1,0.,plate,6.37 if k==2 else 4.12),-X,full=full)
    if full:
        badge(c.front(-1,-.37 if k==3 else 0.,mark,2.82),-X,7.23 if k<2 else 9.)
        for s in S if k==1 else (-1,):
            p=V(-c.x+2.7,s*c.y*.56,c.clear+2.89)
            cylinder(p+X*29,p,3.93,ROUGH,12,4.13)
            cylinder(p,p-X*3.1,4.23,ALLOY,12)
            disk(p-X*3.23,-X,3.41,OBSIDIAN,12,ref=Y)
        if k<=2:
            for i in range(3):
                x=c.front(-1,(.342+i*.052)*-1,.784 if k==0 else .602,1.1)
                bar(x+V(0,-1.7,-1.56),x+V(0,1.6,1.74),1.02,.72,ALLOY)
