"""Air-sealed portals, rain glazing and original weather instruments."""
from weatherworks import *


def portal(g,hole,t,col=BAY,code='',side=-1,safety=False):
    """Hurricane-door pocket, open threshold and a card reader on the jamb."""
    y,w,a,b=hole
    if not g.mid:
        g.sign(-.061,y,b+.137,w+.473,.246,col)
        return
    g.box((-.039,y,b+.141),(.171,w+.411,.279),col,skip=(X,))
    for s in BOTH:
        v=y+(w*.5+.092)*s
        g.box((t*.5,v,(a+b)*.5),(t+.195,.188,b-a),col,skip=(Z,NZ))
        if not g.near:continue
        g.box((t*.5,v-.089*s,(a+b)*.5),(t+.042,.043,b-a-.079),AERIE,skip=(Z,NZ))
        g.sign(-.102,v,b-.359,.177,.084,ALABASTER)
        g.sign(-.102,v,b-.499,.177,.084,ALABASTER)
        g.box((-.048,v,a+.277),(.161,.192,.561),INKBLUE,skip=(X,NZ))
        if s==side:
            g.box((-.139,v,a+1.231),(.108,.151,.292),FOG,.014)
            g.sign(-.195,v,a+1.247,.123,.219,OBSIDIAN)
            g.sign(-.198,v,a+1.318,.086,.041,GLINT)
            for i in range(3):g.sign(-.198,v,a+1.218-.029*i,.064,.012,RIME)
    if not g.near:return
    g.box((.13,y,a+.01),(.444,w-.045,.021),TITANIUM,skip=(NZ,))
    for i in range(3):
        g.face((.013+i*.071,y,a+.022),(.018,0,0),(0,w-.139,0),OBSIDIAN,Z)
    g.box((t+.039,y,b+.127),(.123,w+.43,.256),AERIE,skip=(NX,))
    g.sign(-.129,y,b+.037,w+.256,.034,SILVERY)
    if safety:
        g.chevrons(-.13,y,b+.166,w+.213,.196,OBSIDIAN,SAFFRON,14,.537)
    else:
        for i in BOTH:
            v=y+i*w*.245
            g.sign(-.13,v,b+.149,w*.394,.069,CLEAR)
    with g.frame((t+.112,y,b+.13),yaw=180):
        g.sign(.004,.0,.0,1.978,.243,BAY)
        if code:
            text(g,.0,.0,.0,code,.152,PEARL,1.73,3.911)
        else:
            g.sign(.0,.0,.0,1.284,.046,INDICATOR)


def glazing(g,hole,t,col,screen=False,slats=0):
    """Interior weather sill, overhead storm shutter and a free sightline."""
    y,w,a,b=hole
    if not g.mid:
        g.sign(-.038,y,b+.09,w+.371,.194,col)
        if screen:g.sign(.132,y,.5*(a+b),w,b-a,GLAZED)
        return
    if screen:
        volume(g,.086,.151,y-w*.5,y+w*.5,a,b)
        g.sign(.083,y,.5*(a+b),w,b-a,GLAZED)
        g.face((.153,y,(a+b)*.5),(0,w,0),(0,0,b-a),LACUNA,X)
    g.box((.046,y,a-.046),(.61,w+.284,.125),RIME,skip=(X,NZ))
    g.box((-.08,y,b+.079),(.243,w+.358,.177),col,skip=(X,))
    for s in BOTH:
        v=y+s*(.5*w+.063)
        if g.near:
            g.box((.094,v,(a+b)*.5),(.481,.115,b-a),col,skip=(NZ,Z))
            g.box((.051,v-s*.057,(a+b)*.5),(.309,.061,b-a-.037),FOG,skip=(NZ,Z))
        else:
            g.sign(-.093,v,(a+b)*.5,.129,b-a,col)
    if g.near:
        g.box((.149,y,b-.123),(.062,w,.067),FOG,skip=(Y,NY))
        g.box((t+.028,y,b+.095),(.094,w+.361,.179),col,skip=(NX,))
        g.sign(-.266,y,a-.072,w+.248,.021,BAY)
        if slats:
            for j in range(slats):
                v=y+(j-.5*slats+.5)*w/slats
                with g.frame((-.173,v,(a+b)*.5),yaw=34.81):
                    g.box((0.,0.,0.),(.291,.047,b-a-.037),col if j%3 else FOG,skip=(NZ,Z))
            g.box((-.196,y,.5*(a+b)),(.067,w+.267,.074),FOG)
        elif screen:
            n=max(1,round(w/.804))
            for j in range(1,n):g.box((.13,y+w*(j/n-.5),(a+b)*.5),(.319,.068,b-a-.03),FOG,skip=(Z,NZ))


def corner(g,cx,r,z,top,s,closed=True,colour=BAY):
    """A quarter-circle drum window with a recessed painted rain apron."""
    track=circular(cx,s*abs(cx),r,pi,pi-s*.5*pi,lod(g,9,4,2))
    t=.247
    sill=z+.955
    head=top-.49
    if closed:
        chords(g,offset(track,-t*.5),z,top,t)
    else:
        chords(g,offset(track,-t*.5),z,sill,t)
        chords(g,offset(track,-t*.5),head,top,t)
    if not g.mid:
        edge(g,track,z,top,.0,colour)
        return
    ribbon(g,track,z+.001,sill,-t,.0,CIRRUS,closed=g.near,endcaps=False)
    ribbon(g,track,head,top,-t,.0,colour,closed=g.near,endcaps=False)
    if closed:
        edge(g,track,sill,head,-.041,GLAZED,False,True)
        edge(g,track,sill,head,-.167,LACUNA,True,True)
    if not g.near:return
    ribbon(g,track,sill-.153,sill-.058,-.303,.128,ALABASTER)
    ribbon(g,track,z-.015,z+.462,-.002,.066,colour)
    edge(g,track,z+.523,z+.61,.006,TANGERINE)
    ribbon(g,track,head+.11,head+.196,-.006,.176,ALABASTER)
    for i,p in enumerate(track):
        if i%2==0 and i not in (0,len(track)-1):continue
        x,y,nx,ny=p
        with g.frame((x,y,(sill+head)*.5),yaw=math.degrees(math.atan2(ny,nx))):
            g.box((-.101,0.,0.),(.318,.083,head-sill+.184),RIME,skip=(NZ,Z))
    if closed:ribbon(g,track,head-.349,head-.302,-.184,.011,FOG)


def roof_light(g,p,scale=1.):
    if not g.near:return
    with g.frame(p):
        g.box((.0,.0,-.071),(.349,1.897*scale,.147),AERIE,skip=(Z,))
        g.box((.0,.0,-.139),(.279,1.841*scale,.094),RIME,skip=(Z,))
        for s in BOTH:
            g.box((s*.054,.0,-.193),(.073,1.73*scale,.031),CLEAR,skip=(Z,))


def pinstripe(g,rim,z,d,w,col):
    for p,q in zip(rim,rim[1:]):
        if not math.dist(p[:2],q[:2])>.002:continue
        quad=(station(p,z,d),station(q,z,d),station(q,z,d+w),station(p,z,d+w))
        g.poly(quad,col,Z,[p[:2] for p in quad])


def clock_face(g,x,y,z,r,needle,code='',tint=RIME):
    """A graduated pressure instrument with inset scale and a red telltale."""
    if not g.near:
        disc(g,x,y,z,r,PEARL,7)
        return
    disc(g,x,y,z,r,MERCURY,19)
    disc(g,x-.004,y,z,r*.867,tint,19)
    for i in range(13):
        t=radians(-41.+i*21.83)
        a,b=((y+u*cos(t)*r,z+u*sin(t)*r) for u in (.509 if not i%3 else .647,.791))
        trace(g,x-.006,a,b,r*.061,RUBY if i<2 else OBSIDIAN)
    t=radians(needle)
    trace(g,x-.011,(y-.2*r*cos(t),z-.2*r*sin(t)),(y+.661*r*cos(t),z+.661*r*sin(t)),r*.048,RUBY)
    disc(g,x-.014,y,z,.126*r,INKBLUE,8)
    if code:text(g,x-.007,y,z-.364*r,code,r*.208,INKBLUE,1.438,2.973)


def readout(g,x,y,z,w,h,seed=1,graphic=0):
    """Seven-channel strip chart with logarithmic wind or humidity history."""
    g.sign(x,y,z,w,h,PORTHOLE)
    if not g.near:return
    for i in range(5):
        g.sign(x-.002,y,z+(i-2)*h*.163,w*.881,h*.012,GLAZED)
    for j in range(1,6):
        g.sign(x-.003,y+w*(j/6-.5),z,w*.004,h*.812,GLAZED)
    if graphic==0:
        for k,m in enumerate((TELEMETRY,INDICATOR,STRIP)):
            def pulse(j):
                d=j*.437+seed+k
                f=.12*cos(d)+.081*sin(1.7*d)+.107*noise(j,k,seed)+.111*(k-1)
                return y+w*(j/20.-.5)*.903,z+h*(f-.05)
            for j in range(20):
                trace(g,x-.004-k*.002,pulse(j),pulse(j+1),.012*h,m)
    else:
        for k in range(14):
            a=.104+.627*noise(k,seed)
            g.sign(x-.004,y+w*(k-6.5)/16,z+h*(a-.76)*.5,w*.047,h*a,INDICATOR if k%4 else STRIP)
    g.sign(x-.011,y-.316*w,z+.413*h,.287*w,.021*h,INDICATOR)


def strip_keys(g,x,y,z,w,h,seed=1):
    """Membrane keys and grouped amber tally switches."""
    if not g.near:return
    g.sign(x,y,z,w,h,MONSOON)
    rows=max(2,round(h/.056))
    n=max(4,round(w/.059))
    for j in range(rows):
        for i in range(n):
            col=(RIME if j else TITANIUM) if i<.719*n else (GINGER if j%2 else FOG)
            if i>=n-2 and j==rows-1:col=ALERT if i%2 else INDICATOR
            g.sign(x-.002,y+w*.9*((i+.5)/n-.5),z+h*.89*((j+.5)/rows-.5),
                   w*.722/n,h*.714/rows,col.vary(i+j+seed,.113))


def storm_screen(g,x,y,z,size,seed=1):
    """PPI-style weather display with a counterclockwise sweep and open eye."""
    g.sign(x,y,z,size,size,PORTHOLE)
    if not g.near:return
    dim=GLAZED.glow(.283)
    for i in range(3):ring(g,x-.002,y,z,size*(.136+i*.134),.006*size,dim,18+i*6)
    for j in range(12):
        t=tau*j/12.
        a,b=((y+u*cos(t)*size,z+u*sin(t)*size) for u in (.428,.467))
        trace(g,x-.003,a,b,.012*size,TELEMETRY if j%3==0 else GULF)
    for i in range(32):
        def p(j,band):
            t=j/32.
            a=seed*.4+t*pi*2.841
            r=.026+t*.336+band
            return y+r*cos(a)*size,z+r*sin(a)*size
        thickness=.016+.061*noise(i,seed)
        g.ink(x-.004,[p(i,0.),p(i+1,0.),p(i+1,thickness),p(i,thickness)],
              STRIP if i in (0,1,2,7,9,10) else INDICATOR)
    t=seed*1.162
    trace(g,x-.006,(y,z),(y+.41*size*cos(t),z+.41*size*sin(t)),.008*size,TELEMETRY)
    disc(g,x-.007,y,z,.013*size,INDICATOR,6)


def console(g,p,yaw,count,seed=1,profile='deck'):
    """An angled lookout desk. The tallest point sits below a standing eye."""
    with g.frame(p,yaw=yaw):
        pitch=1.168
        w=pitch*count
        h=.833
        oriented(g,(.0,.0,.68),(1.063,w,1.357))
        g.box((.126,.0,.41),(.68,w-.095,.789),BAY if profile=='deck' else AERIE,
              .037,skip=(NZ,Z))
        g.box((-.037,.0,h-.038),(1.118,w,.093),AMARANTH,.018,skip=(NZ,))
        if not g.mid:
            g.box((.241,0.,1.129),(.469,w-.128,.593),MONSOON)
            return
        g.box((-.592,.0,h-.031),(.047,w+.019,.103),MONSOON,skip=(X,))
        if g.near:
            for i in BOTH:
                g.box((-.021,(w*.5-.027)*i,.331),(.956,.076,.658),TITANIUM,skip=(NZ,))
            g.box((.231,.0,.123),(.511,w+.019,.236),OBSIDIAN,skip=(NZ,))
            g.cyl((-.41,-w*.5,.204),(-.41,w*.5,.204),.032,SILVERY,9)
            # Rear access covers, fan grille and service disconnects.
            for j in range(count):
                y=(j-(count-1)*.5)*pitch
                g.face((.47,y,.43),(0,1.116,0),(0,0,.578),AERIE,X)
                g.face((.474,y,.514),(0,.961,0),(0,0,.174),OBSIDIAN,X)
                for k in range(3):
                    g.face((.48,y,.461+k*.052),(0,.973,0),(0,0,.026),FOG,X)
                g.sign(-.218,y,.438,1.067,.613,MONSOON)
                g.sign(-.221,y,.498,.963,.123,TITANIUM)
                g.box((-.231,y,.552),(.089,.241,.052),SILVERY,skip=(X,))
        for j in range(count):
            y=(j-(count-1)*.5)*pitch
            mode=(seed+j)%3
            with g.frame((.214,y,h+.268),pitch=-19.344):
                g.box((.0,.0,.0),(.408,pitch-.027,.656),INKBLUE,.038)
                if not g.near:
                    g.sign(-.207,.0,.0,.886,.474,PORTHOLE)
                    continue
                g.sign(-.208,0.,0.,1.069,.591,AERIE if mode==1 else MONSOON)
                if mode==0:
                    storm_screen(g,-.211,-.183,.0,.517,seed+j)
                    readout(g,-.211,.288,.089,.356,.248,seed+j,1)
                    g.sign(-.216,.284,-.113,.359,.081,INKBLUE)
                    text(g,-.22,.284,-.111,'SCAN',.052,GLINT,1.561,3.535)
                elif mode==1:
                    for s in BOTH:
                        clock_face(g,-.21,.257*s,.056,.214,123.+s*58.,'MB' if s>0 else 'PS')
                        g.sign(-.213,.257*s,-.199,.391,.052,FOG)
                        g.sign(-.215,.257*s,-.199,.307,.022,GULF)
                else:
                    readout(g,-.211,0.,.068,.981,.351,seed+j)
                    for i in range(14):g.sign(-.214,(i-6.5)*.069,-.188,.044,.047,INDICATOR if i<6 else FOG)
                g.box((.19,.0,.092),(.061,pitch-.103,.261),FOG,skip=(NX,))
                for i in range(4):
                    g.face((.226,.0,.019+i*.049),(0,pitch-.193,0),(0,0,.022),BLACK,X)
            if not g.near:continue
            with g.frame((-.289,y,h+.055),pitch=-82.719):
                g.box((.0,.0,.0),(.071,.929,.29),INKBLUE,.013)
                strip_keys(g,-.038,-.121,.0,.546,.228,seed+j)
                for s in BOTH:
                    u=.303+s*.061
                    g.cyl((-.029,u,.0),(-.078,u,.0),.044,CARBON,9)
                    disc(g,-.081,u,.0,.028,GINGER if s==1 else RIME,9)
                    g.sign(-.083,u,.015,.007,.031,SILVERY)
            if mode==0:
                g.box((-.381,y-.501,h+.087),(.262,.073,.151),OBSIDIAN,.021)
                for i in range(5):g.sign(-.515,y-.501,h+.038+i*.024,.046,.006,FOG)


def cabinet(g,p,yaw,channels=3,seed=1,head='DATOS'):
    """Recorder cabinets with louvred service panels, patch bays and meter card."""
    with g.frame(p,yaw=yaw):
        w=.829*channels
        oriented(g,(0.,0.,1.113),(.867,w,2.218))
        g.box((0.,0.,1.094),(.813,w,2.178),MONSOON,.047,skip=(NZ,))
        if not g.mid:return
        g.box((.0,.0,.109),(.869,w+.052,.221),OBSIDIAN,skip=(NZ,))
        g.box((.0,.0,2.194),(.914,w+.017,.101),RIME,.018)
        for k in range(channels):
            y=.829*(k-(channels-1)*.5)
            tone=RIME if k==(seed%channels) else AERIE
            g.box((-.417,y,1.207),(.141,.787,1.861),tone,skip=(X,))
            if not g.near:continue
            for z in (.52,1.216,1.873):
                g.box((-.486,y+.338,z),(.054,.031,.138),TITANIUM,skip=(X,))
            g.sign(-.491,y,.623,.611,.507,OBSIDIAN)
            for i in range(8):g.sign(-.495,y,.432+.054*i,.602,.029,TITANIUM)
            g.sign(-.491,y,1.209,.64,.412,CARBON)
            for j in range(4):
                z=1.094+j*.083
                g.sign(-.497,y,z,.591,.049,TITANIUM)
                g.sign(-.499,y-.129,z,.259,.022,BLACK)
                for i in range(4):
                    g.sign(-.499,y+.05+i*.059,z,.036,.024,
                           INDICATOR if noise(seed,i,j,k)<.613 else ALERT if i==3 else FOG)
            g.sign(-.491,y,1.691,.65,.413,MONSOON)
            if k%2==seed%2:
                for s in BOTH:clock_face(g,-.494,y+.157*s,1.691,.14,13+203*noise(seed,k,s))
            else:readout(g,-.494,y,1.691,.532,.301,k+seed,k%2)
            if k==0:text(g,-.491,y,2.019,head,.091,INKBLUE,1.842,3.633)
            else:
                g.sign(-.491,y+.163,2.019,.254,.112,TITANIUM)
                text(g,-.493,y+.163,2.019,'R'+str(k+seed),.061,PEARL,1.788,3.614)
                g.sign(-.491,y-.118,2.019,.167,.061,TANGERINE)
            g.face((.415,y,1.217),(0,.75,0),(0,0,1.79),AERIE,X)
            for j in range(4):g.face((.42,y,1.681+.065*j),(0,.62,0),(0,0,.042),MONSOON,X)
        if g.near:
            for s in BOTH:
                side=s*(w*.5+.013)
                g.face((.0,side,1.637),(.619,0.,0.),(0,0,.377),FOG,mul(Y,s))
                for i in range(6):
                    g.face((.0,side+s*.004,1.489+.057*i),(.571,0.,0.),(0,0,.031),INKBLUE,mul(Y,s))


def stool(g,p,yaw=0):
    """A low rolled-edge stool, tucked under a field console."""
    if not g.mid:return
    with g.frame(p,yaw=yaw):
        cylinder(g,0,0,.011,.088,.232,TITANIUM,10 if g.near else 5)
        cylinder(g,0,0,.078,.547,.056,MERCURY,8 if g.near else 4)
        g.cyl((0,0,.48),(0,0,.592),.231,BAYOU,14 if g.near else 6,r2=.288)
        if g.near:
            g.loop((0.,0.,.561),Z,.267,.021,FOG,14,5)
            g.loop((0.,0.,.248),Z,.18,.019,MONSOON,14,5)
            g.cyl((0.,0.,.251),(.18,.0,.246),.018,TITANIUM,6)
            g.cyl((0.,0.,.251),(-.18,.0,.246),.018,TITANIUM,6)
        oriented(g,(.0,.0,.299),(.438,.438,.587))
