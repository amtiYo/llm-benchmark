"""Skyline markers of the Riptide islands."""
from roofs import *

def turbine(g):
    g.part()
    shell=paint('d9dfd9')
    warning=paint('da5d36')
    lower=aged('6d807e')
    count=30 if g.near else 19 if g.mid else 10
    # Buried as a monopile for placement on either the reef or a ridgeline.
    g.cyl((0,0,-18),(0,0,.485),2.412,lower,count,2.29)
    g.cyl((0,0,.028),(0,0,.482),3.051,CONCRETE,count,2.991)
    g.cyl((0,0,.481),(0,0,.612),2.347,IRON,count)
    g.solid((0,0,-.394),(5.062,5.062,1.724))
    def radius(z):
        return 2.084-(z-.6)*.0145
    marks=[(.514,1.83,DARK),(1.83,6.972,shell),(6.972,8.822,warning),
           (8.822,10.031,shell),(10.031,10.538,warning),(10.538,61.635,shell)]
    for start,end,m in marks:
        g.cyl((0,0,start),(0,0,end),radius(start),m,count,radius(end),caps=False)
    for k in range(6):
        right=radius(5.5+10.2*k)*1.887
        g.solid((0,0,5.62+k*10.2),(right,right,10.206))
    if g.mid:
        for i in range(5):
            z=11.208+10.612*i
            g.cyl((0,0,z),(0,0,z+.115),radius(z)+.025,shell.tint(.681),count,caps=False)
        # Recessed inspection entrance and access landing.
        with g.frame((-2.052,0,.464)):
            g.box((0,0,1.289),(.341,1.337,2.571),DARK,.048)
            g.box((-.162,0,1.269),(.08,1.206,2.485),shell,.028)
            g.box((-.514,0,.079),(1.195,2.044,.156),IRON,.014)
            for i in range(3):
                g.box((-1.247-.264*i,0,.009-.182*i),(.29,1.586,.116),DARK,.014)
                g.box((-1.353-.264*i,0,.072-.182*i),(.082,1.587,.027),YELLOW)
            if g.near:
                for s in BOTH:
                    rail(g,(-.638,s*1.001,.143),.087,.893,YELLOW,IRON,False,True)
                    g.beam((-.127,s*.966,1.035),(-1.138,s*.966,1.035),.069,.069,YELLOW)
                    g.cyl((-1.131,s*.966,.145),(-1.131,s*.966,1.036),.034,YELLOW,7)
                g.box((-.242,.428,1.136),(.093,.047,.337),INK,.017)
                plate(g,-.208,0,1.642,'NW 14',.674,.273)
                g.chevrons(-.21,0,.512,1.082,.139,YELLOW,INK,9)
                wall_lamp(g,.979,1.919)
        if g.near:
            for i in range(30):
                angle=tau*i/30
                x,y=2.189*cos(angle),2.189*sin(angle)
                g.cyl((x,y,.598),(x,y,.689),.051,ZINC,6,smooth=False)
        with g.frame((-2.032,0,4.981)):
            g.box((.013,0,0),(.106,1.758,2.211),shell,.045)
            g.brand(-.046,0,.556,.614,TIDE)
            text(g,-.048,0,-.418,'14',.774,INK,1.664)
            if g.near:
                g.bolts(-.048,0,0,1.544,1.972,.021,IRON)
    g.cyl((0,0,61.609),(0,0,62.773),1.211,DARK,count,1.381)
    g.cyl((0,0,61.718),(0,0,62.136),1.273,shell,count,1.335,caps=False)
    g.box((-.071,0,64),(8.706,3.376,3.151),shell,.527,grid=1.617,solid=True)
    g.box((3.956,0,64.003),(1.249,3.16,2.798),warning,.261)
    g.cyl((-5.27,0,64),(-4.263,0,64),.849,IRON,count,1.311)
    g.cyl((-5.184,0,64),(-4.914,0,64),1.026,DARK,count)
    g.box((.824,0,65.497),(4.156,2.745,.464),shell.tint(.91),.148)
    if g.mid:
        for yaw in (90,270):
            with g.frame(yaw=yaw):
                g.sign(-1.692,0,63.297,7.618,.195,TIDE)
                g.brand(-1.697,-2.564,64.333,.877,TIDE)
                text(g,-1.699,.608,64.286,'RIPTIDE',.712,INK,1.763,2.629,.974,.11)
                if g.near:
                    for k in range(7):
                        g.sign(-1.701,-2.887+.993*k,64.083,.019,1.886,IRON)
        with g.frame((4.541,0,64),yaw=180):
            slatted_vent(g,0,0,2.411,1.816,IRON)
        g.cyl((1.745,0,65.616),(1.745,0,66.309),.069,DARK,8)
        g.cyl((1.745,0,66.29),(1.745,0,66.623),.154,NEON,9,.139)
        g.cyl((1.745,0,66.611),(1.745,0,66.703),.181,IRON,8)
        if g.near:
            for side in BOTH:
                with g.frame((.823,side*1.231,65.713),yaw=90):
                    rail(g,ZERO,3.661,.899,STEEL,STEEL,False,True)

def rotor(g):
    g.part()
    shell=paint('ebeee4')
    tip=paint('dd562d')
    count=26 if g.near else 16 if g.mid else 9
    g.revolved((.418,0,0),(-2.307,0,0),[(0,1.134),(.348,1.384),(.627,1.184),(.849,.721),(1,.193)],
               [shell,shell,shell,tip],count)
    g.cyl((-.346,0,0),(-.147,0,0),1.431,DARK,count)
    if g.near:
        g.cyl((-2.305,0,0),(-2.394,0,0),.192,STEEL,18,.047)
    # Twisted section data, radius, chord, thickness, pitch, sweep and coning.
    profile=[(1.11,1.242,1.212,-44,.014,-.041),(1.774,1.249,1.199,-42,0,-.046),
             (2.616,1.519,1.122,-39,.097,-.081),(4.277,2.058,.883,-34,.274,-.137),
             (5.947,2.217,.691,-29,.368,-.193),(9.428,2.072,.452,-22,.352,-.297),
             (14.977,1.762,.334,-15,.303,-.478),(19.671,1.389,.246,-9,.157,-.584),
             (23.156,1.027,.158,-4,-.052,-.631),(24.719,.923,.144,-3,-.148,-.71),
             (26.075,.798,.12,-2,-.228,-.754),(27.482,.64,.105,-1,-.348,-.813),
             (28.47,.424,.088,1,-.51,-.904),(28.92,.17,.047,3,-.757,-1.039)]
    for i in range(3):
        with g.frame(roll=120*i+14):
            if g.mid:
                g.cyl((0,0,1.041),(0,0,1.791),.693,STEEL,14)
                g.cyl((0,0,1.308),(0,0,1.535),.748,DARK,14)
            if g.near:
                for k in range(12):
                    t=tau*k/12
                    x,y=cos(t)*.667,sin(t)*.667
                    g.cyl((x,y,1.507),(x,y,1.611),.051,ZINC,6)
            rings=[]
            levels=profile if g.near else [profile[j] for j in ([0,2,4,6,8,9,10,11,13] if g.mid else [0,4,6,8,10,13])]
            sides=16 if g.near else 8
            for z,w,h,ang,sweep,offset in levels:
                phi=radians(ang)
                row=[]
                for k in range(sides):
                    t=k*tau/sides
                    u,v=cos(t),sin(t)
                    x=h*(.5*u*(1-.317*v)+.095*(1-v*v))
                    y=w*.5*v
                    row.append((offset+cos(phi)*x-sin(phi)*y,sweep+sin(phi)*x+cos(phi)*y,z))
                rings.append(row)
            normals=[]
            for j,row in enumerate(rings):
                n=[]
                for k in range(sides):
                    turn=sub(row[(k+1)%sides],row[(k-1)%sides])
                    radial=sub(rings[min(j+1,len(rings)-1)][k],rings[max(0,j-1)][k])
                    n.append(unit(cross(turn,radial)))
                normals.append(n)
            for j,(prev,curr) in enumerate(zip(rings,rings[1:])):
                z0,z1=levels[j][0],levels[j+1][0]
                material=tip if z0>=26.07 or 23.152<=z0<24.718 else shell
                for k in range(sides):
                    l=(k+1)%sides
                    uv0,uv1=2.5*k/sides,2.5*(k+1)/sides
                    g.poly((prev[k],prev[l],curr[l],curr[k]),material,
                           uv=[(uv0,z0),(uv1,z0),(uv1,z1),(uv0,z1)],
                           normals=(normals[j][k],normals[j][l],normals[j+1][l],normals[j+1][k]))
            g.poly(rings[-1],tip,Z)

def gallery(g,p,r,h=1.069,material=STEEL,n=24):
    with g.frame(p):
        if g.mid:
            for i in range(n):
                theta=tau*i/n
                x,y=r*cos(theta),r*sin(theta)
                if g.near:
                    g.cyl((x,y,0),(x,y,h),.037,material,6)
                else:
                    g.box((x,y,h*.5),(.081,.081,h),material)
            for z,t in ((h,.043),(h*.496,.029)):
                g.loop((0,0,z),Z,r,t,material,n+4,6 if g.near else 4)
        else:
            g.cyl((0,0,0),(0,0,h*.36),r,material,12)

def lantern(g):
    r0,r1=3.128,1.866
    count=36 if g.near else 22 if g.mid else 12
    shell=plaster('eee6d0')
    signal=plaster('cb4f35')
    copper=aged('366967')
    z0,z1=4.286,21.484
    def radius(z):
        return r0+(z-z0)*(r1-r0)/(z1-z0)
    # Masonry bands share seam vertices to preserve their taper.
    strips=[(z0,4.948,DARK),(4.948,7.408,shell),(7.408,10.813,signal),(10.813,14.61,shell),
            (14.61,18.066,signal),(18.066,20.837,shell),(20.837,z1,copper)]
    for k,(a,b,m) in enumerate(strips):
        g.cyl((0,0,a),(0,0,b),radius(a),m,count,radius(b),caps=False)
        if g.near and k in (1,3,5):
            g.cyl((0,0,a-.128),(0,0,a+.085),radius(a)+.045,m.tint(.859),count,caps=False)
    for i in range(5):
        h=(z1-z0)/5
        z=z0+h*(i+.5)
        r=radius(z)*.949
        g.solid((0,0,z),(2*r,1.271*r,h))
        g.solid((0,0,z),(1.291*r,2*r,h))
    g.cyl((0,0,4.15),(0,0,4.569),3.347,CONCRETE,count,3.257)
    if g.mid:
        for index,z in enumerate((6.211,9.092,12.681,16.445,19.521)):
            for yaw in (0,180):
                with g.frame(yaw=yaw+index*39):
                    x=-radius(z)
                    g.cyl((x+.084,0,z),(x-.087,0,z),.472,DARK,14)
                    g.cyl((x-.069,0,z),(x-.105,0,z),.382,PANES,14)
                    if g.near:
                        g.loop((x-.117,0,z),X,.432,.048,IVORY,17,5)
                        g.box((x-.129,0,z),(.041,.744,.065),IVORY)
                        g.box((x-.129,0,z),(.041,.065,.744),IVORY)
    # Stone corbels ventilate the gallery deck.
    g.cyl((0,0,20.844),(0,0,21.614),1.966,copper,count,2.733)
    g.cyl((0,0,21.562),(0,0,21.833),2.918,DARK,count)
    g.cyl((0,0,21.811),(0,0,21.952),2.967,IVORY,count)
    if g.near:
        for i in range(18):
            with g.frame(yaw=i*20):
                g.beam((1.779,0,20.527),(2.743,0,21.595),.159,.143,copper)
    gallery(g,(0,0,21.931),2.814,1.113,DARK,24 if g.near else 12)
    g.solid((0,0,21.526),(5.476,5.476,.879))
    g.solid((0,0,23.914),(3.715,3.715,3.924))
    g.cyl((0,0,21.893),(0,0,22.559),1.847,copper,count)
    g.cyl((0,0,22.513),(0,0,22.714),1.988,INK,count)
    g.cyl((0,0,24.839),(0,0,25.162),1.893,copper,count)
    g.cyl((0,0,25.132),(0,0,25.353),2.137,INK,count,2.12)
    g.cyl((0,0,25.35),(0,0,26.721),2.088,copper,count,.176)
    g.cyl((0,0,26.684),(0,0,27.772),.113,STEEL,9,.057)
    g.cyl((0,0,27.672),(0,0,27.911),.136,NEON,9,.113)
    amber=lamp('ffbf5b',5.81)
    if g.mid:
        # A luminous stepped Fresnel optic remains visible from the island.
        g.cyl((0,0,22.683),(0,0,24.939),.321,STEEL,14)
        g.revolved((0,0,22.906),(0,0,24.644),
                   [(0,.544),(.157,.814),(.419,.953),(.614,.927),(.858,.811),(1,.533)],amber,18)
        if g.near:
            for i in range(9):
                z=23.132+i*.162
                rad=.799+.167*sin(i*pi/8)
                g.cyl((0,0,z),(0,0,z+.045),rad,lamp('ffeec4',8.5),24,rad+.038,caps=False)
        for i in range(14):
            angle=tau*i/14
            x,y=1.779*cos(angle),1.779*sin(angle)
            g.cyl((x,y,22.598),(x,y,25.021),.074,DARK,6)
            if g.near:
                g.beam((x*1.178,y*1.178,25.346),(x*.099,y*.099,26.711),.052,.064,copper.tint(1.151))
        g.loop((0,0,23.782),Z,1.781,.048,DARK,20,5)
    else:
        g.cyl((0,0,22.637),(0,0,24.887),1.648,amber,12)

def lighthouse(g):
    from industry import terminal
    d,w,t=7.231,8.422,.295
    high=3.817
    foundation(g,8.638,9.327,(0,0),BASALT,plaster('b6a58c'),'tile')
    for p in [(-1.846,-2.116,.185),(1.629,2.203,.186),(-1.918,1.917,.186)]:
        g.spot(p)
    for side,p,yaw,width in elevations(d,w,t):
        g.part(side,'wall')
        with g.frame(p,yaw):
            if side=='front':
                holes=[(0,1.946,FLOOR,2.917),(-2.732,1.404,1.142,2.579),(2.723,1.404,1.142,2.579)]
            elif side=='back':
                holes=[(0,1.847,FLOOR,2.871),(2.583,1.427,1.364,2.618)]
            else:
                holes=[(0,2.424,1.222,2.766)]
            wall(g,width,high,holes,PLASTER,t,plaster('d7c5aa'),base=(.759,rock('635b51')),
                 stripe=(3.494,.154,RED))
            for h in holes:
                trim(g,h,t,MARINE,LINEN)
                if h[2]>.5:
                    shutters(g,h,(MARINE,SAGE),.418)
            if side=='front':
                for s in BOTH:
                    wall_lamp(g,s*1.39,2.441)
                    downpipe(g,s*3.983,high)
                if g.mid:
                    g.box((-.254,0,3.188),(.867,3.143,.216),MARINE,.021)
                    g.box((-.373,0,3.502),(.152,2.421,.497),SEA_COAT,.019)
                    text(g,-.455,0,3.497,'BEACON',.301,BONE_COAT,1.612,3.022,1.052)
                if g.near:
                    for s in BOTH:
                        g.beam((-.062,s*1.258,2.767),(-.676,s*1.258,3.084),.092,.107,ASH)
            if side=='back':
                if g.mid:
                    life_ring(g,(-.119,-2.586,1.883),.467)
                with g.frame((t,0,0),yaw=180):
                    wall_art(g,2.571,1.96,2.018,1.507)
            if side=='west':
                if g.mid:
                    life_ring(g,(-.174,2.36,1.877),.391)
                with g.frame((t,0,FLOOR),yaw=180):
                    counter(g,(-.46,0,0),4.793,.824,.945,TEAK,ASH)
                    terminal(g,(-.487,1.608,.947))
                    if g.near:
                        for i in range(5):
                            g.box((-.459,-1.34,.969+.062*i),(.322,.524,.061),TEAK.vary(i),.006)
            if side=='east':
                meter(g,-2.289,1.733)
                fanbox(g,(0,2.342,2.526),IVORY,.869)
                with g.frame((t,0,FLOOR),yaw=180):
                    counter(g,(-.36,0,0),3.541,.639,1.009,MARINE,CEMENT)
    flat(g,8.411,9.218,high-.014,PLASTER,CONCRETE,RED,.347,.328)
    lantern(g)
    pendant(g,(0,0,3.775),.653,SEA_COAT)
    for side in BOTH:
        ceiling_strip(g,(0,side*2.822,3.723),1.619)

SEA_COAT=paint('234858')
BONE_COAT=paint('ebe6d7')

def stevedore_cab(g,p,paintwork):
    with g.frame(p):
        g.box((0,0,.138),(3.196,2.638,.284),DARK,.057,solid=True)
        g.box((0,0,.474),(2.796,2.234,.644),paintwork,.066)
        g.box((0,0,1.626),(2.668,2.137,1.716),PANES,.077,solid=True)
        g.box((0,0,2.552),(2.896,2.321,.243),paintwork,.06)
        if g.mid:
            for yaw,w,d in ((0,2.187,2.666),(90,2.707,2.151),(180,2.187,2.666),(270,2.707,2.151)):
                with g.frame(yaw=yaw):
                    for i in (-1,0,1):
                        g.box((-d*.5,i*(w*.5-.088),1.671),(.093,.105,1.782),INK,.009)
                    g.box((-d*.5,0,1.238),(.086,w-.041,.081),IRON,.007)
                    if g.near:
                        for s in BOTH:
                            g.sign(-d*.5-.009,s*w*.264,2.021,w*.416,.621,PANES.tint(1.184))
            with g.frame((-1.402,0,.461)):
                g.chevrons(0,0,0,2.094,.308,YELLOW,INK,12)
                if g.near:
                    for side in BOTH:
                        g.box((.0,side*.859,.712),(.167,.443,.193),IRON,.013)
                        g.sign(-.087,side*.859,.711,.366,.12,GLOW.glow(2.816))
            g.box((.0,0,2.684),(2.986,2.407,.077),IVORY,.012)
            g.cyl((1.129,.689,2.713),(1.129,.689,2.813),.126,DARK,8)
            g.cyl((1.129,.689,2.806),(1.129,.689,2.988),.096,AMBER,8,.078)

def crane(g):
    ochre=aged('d79637')
    new=paint('eaaa44')
    blue=aged('315766')
    g.part('base','base')
    for s in BOTH:
        y=s*4.156
        g.box((0,y,.041),(13.433,1.713,.333),CONCRETE,.036,grid=1.617,solid=True)
        g.box((0,y,.211),(13.192,.287,.149),DARK,.017)
        for t in BOTH:
            x=t*4.813
            g.box((x,y,.545),(2.594,1.34,.742),blue,.081,solid=True)
            g.box((x,y,.978),(2.687,1.467,.162),ochre,.021)
            if g.near:
                for i in BOTH:
                    for j in BOTH:
                        g.cyl((x+.868*i,y+j*.607,.563),(x+.868*i,y+j*.73,.563),.289,INK,12)
                        g.cyl((x+.868*i,y+j*.728,.563),(x+.868*i,y+j*.763,.563),.158,IRON,9)
                with g.frame((x,y+s*.677,.556),yaw=-s*90):
                    g.chevrons(0,0,0,1.083,.409,YELLOW,INK,7)
    g.spot((-2.161,1.304,.008))
    g.spot((2.161,-1.304,.008))
    for sign in BOTH:
        g.part('west' if sign<0 else 'east','wall')
        for s in BOTH:
            low=(4.813*s,4.156*sign,.896)
            top=(2.574*s,1.819*sign,11.538)
            g.beam(low,top,.811,.796,ochre,.044,grid=1.201)
            for i in range(5):
                p=lerp(low,top,(i+.5)/5)
                g.solid(p,(1.163,1.161,2.136))
            if g.mid:
                for edge in BOTH:
                    shift=(0,.317*edge,0)
                    g.beam(add(low,shift),add(top,shift),.129,.951,new,.008)
                g.beam(lerp(low,top,.594),(0,sign*1.854,11.221),.33,.291,blue)
                if g.near:
                    for i in range(4):
                        k=i*.221+.141
                        g.beam(lerp(low,top,k),lerp(low,top,k+.017),.941,.934,blue,.018)
        g.box((0,3.54*sign,4.09),(8.431,.412,.631),ochre,.029,solid=True)
        g.box((0,2.121*sign,10.691),(5.911,.546,.574),ochre,.024)
        if g.mid:
            with g.frame((0,3.744*sign,4.09),yaw=-90*sign):
                g.box((-.069,0,0),(.143,5.559,.844),blue,.027)
                text(g,-.147,.518,0,'QUAY 5',.483,IVORY,1.754,3.041,1.217,.071)
                g.brand(-.147,-1.877,0,.477,YELLOW)
            if g.near:
                for j in BOTH:
                    g.beam((3.972*j,3.544*sign,4.083),(-3.975*j,2.412*sign,9.184),.143,.14,blue)
    g.part('roof','roof')
    # Twin-track overhead carriage and service deck.
    for sign in BOTH:
        y=sign*1.955
        g.box((0,y,11.734),(16.651,.769,1.061),ochre,.062,grid=1.64,solid=True)
        if g.mid:
            g.box((0,y,11.291),(16.796,.923,.118),DARK,.007)
            g.box((0,y,12.284),(16.773,.836,.151),new,.013)
            with g.frame((0,y+sign*.397,11.797),yaw=-90*sign):
                g.box((-.046,0,0),(.163,6.874,.947),BONE_COAT,.009)
                g.brand(-.131,-2.628,0,.688,SALMON_COAT)
                text(g,-.133,.634,0,'RIPTIDE',.669,INK,1.732,3.28,1.144,.101)
                for side in BOTH:
                    g.chevrons(-.019,side*7.493,0,1.467,.597,YELLOW,INK,7)
                if g.near:
                    for side in BOTH:
                        g.sign(-.023,side*4.947,0,1.724,.144,BONE_COAT)
                        g.box((-.117,side*5.986,0),(.258,.432,.244),DARK,.019)
                        g.sign(-.252,side*5.986,0,.337,.128,GLOW.glow(2.318))
            with g.frame((0,y+sign*.324,12.358),yaw=90):
                rail(g,ZERO,16.481,1.038,new,IRON,False,True)
            if g.near:
                for i in range(16):
                    x=-7.733+i*1.029
                    g.box((x,y,11.792),(.104,.871,.791),new)
    for x in (-7.948,-1.931,1.931,7.948):
        g.box((x,0,11.871),(.71,3.989,.731),blue,.027)
    g.box((-.971,0,12.477),(7.327,3.947,.414),IRON,.019,solid=True)
    g.box((-2.543,0,13.119),(2.916,3.427,1.336),blue,.119,solid=True)
    if g.mid:
        with g.frame((-4.011,0,13.193)):
            slatted_vent(g,0,0,2.677,.783,STEEL)
    # Suspended operator station and the striped cargo spreader.
    stevedore_cab(g,(-5.859,-2.648,8.489),new)
    for x in (-6.756,-4.923):
        g.beam((x,-3.583,11.082),(x,-1.946,12.128),.171,.187,blue)
    trolley=4.317
    g.box((trolley,0,11.043),(2.276,4.333,.427),DARK,.051)
    g.box((trolley,0,10.617),(1.912,3.036,.819),new,.057,solid=True)
    g.box((trolley,0,5.133),(1.316,4.564,.434),new,.041,solid=True)
    for s in BOTH:
        g.box((trolley,s*1.983,4.862),(2.306,.408,.269),DARK,.026)
        for k in BOTH:
            g.cyl((trolley+s*.624,k*1.403,10.413),(trolley+s*.414,k*1.986,5.316),.036,INK,6 if g.mid else 4)
        if g.mid:
            with g.frame((trolley+s*.663,0,5.118),yaw=180 if s>0 else 0):
                g.chevrons(0,0,0,4.374,.267,YELLOW,INK,23)
            g.cyl((trolley,s*.911,10.494),(trolley,s*1.124,10.494),.584,blue,13)
            g.cyl((trolley,s*1.108,10.494),(trolley,s*1.186,10.494),.481,IRON,11)
    # Crown and cable stays.
    for sx,sy in product(BOTH,repeat=2):
        a=(sx*1.996,sy*1.776,12.441)
        b=(sx*.734,sy*.921,22.857)
        g.beam(a,b,.327,.326,ochre,.034)
        if g.mid:
            for i in range(6):
                lo=lerp(a,b,i/6)
                hi=lerp(a,b,(i+1)/6)
                c=(-hi[0],hi[1],hi[2]) if i%2==0 else (hi[0],-hi[1],hi[2])
                g.beam(lo,c,.126,.118,blue)
                if g.near and sx>0:
                    g.beam(lo,(-lo[0],lo[1],lo[2]),.148,.152,new)
        end=(7.976*sx,sy*1.938,12.348)
        g.cyl(b,end,.071,DARK,7 if g.mid else 4)
        if g.near:
            g.cyl(add(b,(0,0,-.489)),add(end,(-.566*sx,0,0)),.047,STEEL,6)
    g.solid((0,0,17.713),(2.754,2.474,10.101))
    g.box((0,0,22.877),(2.274,2.342,.385),new,.039)
    if g.mid:
        for i in BOTH:
            g.cyl((0,i*.673,22.876),(0,i*1.123,22.876),.618,blue,15)
            g.cyl((0,i*1.119,22.876),(0,i*1.201,22.876),.524,IRON,13)
        g.cyl((.773,0,22.977),(.773,0,23.482),.146,INK,8)
        g.cyl((.773,0,23.472),(.773,0,23.836),.171,NEON,8,.123)
        if g.near:
            for i in range(17):
                z=12.576+i*.507
                g.cyl((-.373,.092,z),(.373,.092,z),.029,STEEL,6)
            for s in BOTH:
                g.cyl((s*.359,.092,12.376),(s*.359,.092,21.736),.044,STEEL,6)

SALMON_COAT=paint('e75e34')

def reflector(g):
    """Parabolic reflector, back trusses, feed horn and four feed-support legs."""
    radius=11.462
    rise=3.197
    curve=rise/(radius*radius)
    focus=.25/curve
    aperture=paint('deded1')._replace(rough=.442,metal=.319)
    ribs=paint('9ba8a7')
    ring_count=12 if g.near else 7 if g.mid else 4
    divisions=56 if g.near else 32 if g.mid else 16
    def point(r,a,dz=0.):
        return r*cos(a),r*sin(a),curve*r*r+dz
    def normal(r,a):
        return unit((-2*curve*r*cos(a),-2*curve*r*sin(a),1))
    # Panel patches carry individual values, with continuous normals and narrow reveals.
    for layer in range(ring_count):
        r0=.911+(radius-.911)*layer/ring_count
        r1=.911+(radius-.911)*(layer+1)/ring_count
        for sector in range(divisions):
            a0=tau*sector/divisions
            a1=tau*(sector+1)/divisions
            dtheta=.007/r0 if g.near else 0
            dr=.009 if g.near else 0
            pts=[point(r0+dr,a0+dtheta),point(r1-dr,a0+dtheta),
                 point(r1-dr,a1-dtheta),point(r0+dr,a1-dtheta)]
            uv=[(.414*x,.414*y) for x,y,z in pts]
            norms=[normal(r0,a0),normal(r1,a0),normal(r1,a1),normal(r0,a1)]
            mat=aperture.vary(421*layer+sector,.071)
            if (sector%14==1 and layer in (2,3)) or (sector%11==4 and layer==ring_count-2):
                mat=mat.tint(.846)
            g.poly(pts,mat,Z,uv,norms)
            if g.near:
                backing=[point(r0,a0,-.077),point(r1,a0,-.077),point(r1,a1,-.077),point(r0,a1,-.077)]
                g.poly(backing,IRON,NZ,uv,[mul(q,-1) for q in norms])
                g.poly([add(q,(0,0,.022)) for q in backing],DARK,Z,uv,norms)
            else:
                g.poly([add(q,(0,0,-.061)) for q in pts],DARK,NZ,uv,[mul(q,-1) for q in norms])
    g.cyl((0,0,-.518),(0,0,.033),1.438,SEA_COAT,divisions,.943)
    g.cyl((0,0,-.411),(0,0,.298),.686,IRON,divisions//2,.448)
    g.cyl((0,0,rise-.327),(0,0,rise+.039),radius+.059,SALMON_COAT,divisions,caps=False)
    g.cyl((0,0,rise-.391),(0,0,rise-.273),radius+.081,DARK,divisions,caps=False)
    if g.mid:
        g.loop((0,0,rise+.057),Z,radius,.089,BONE_COAT,divisions,6 if g.near else 4)
    if g.near:
        # The underside is visible from the valley below the array.
        radial_steps=6
        for i in range(24):
            a=i*tau/24
            for j in range(radial_steps):
                u0=j/radial_steps
                u1=(j+1)/radial_steps
                r0=1.307+u0*(radius-1.307)
                r1=1.307+u1*(radius-1.307)
                a0=point(r0,a,-.179)
                b0=point(r0,a,-1.549+u0*1.221)
                a1=point(r1,a,-.179)
                b1=point(r1,a,-1.549+u1*1.221)
                g.beam(a0,a1,.116,.141,ribs)
                g.beam(b0,b1,.117,.127,ribs)
                g.beam(a0 if j%2 else b0,b1 if j%2 else a1,.084,.093,DARK)
                g.beam(a0,b0,.087,.089,IRON)
        for t in (0,2/6,4/6,1):
            r=1.307+(radius-1.307)*t
            z=curve*r*r-1.549+t*1.221
            g.loop((0,0,z),Z,r,.083,ribs,36,5)
    elif g.mid:
        for i in range(16):
            a=i*tau/16
            for j in range(3):
                r0=1.327+3.379*j
                r1=r0+3.379
                g.beam(point(r0,a,-1.301+.303*j),point(r1,a,-.998+.303*j),.18,.181,ribs)
    # The receiver sits at the focus of the parabola.
    g.revolved((0,0,focus-.144),(0,0,focus+3.316),[(0,.468),(.318,1.016),(.751,1.018),(.958,.676),(1,.679)],
               [STEEL,SEA_COAT,IVORY,SALMON_COAT],20 if g.mid else 9)
    g.cyl((0,0,focus+.917),(0,0,focus+1.236),1.069,SALMON_COAT,20 if g.mid else 9)
    g.cyl((0,0,focus-.184),(0,0,focus-.103),.397,AQUA.glow(2.637),12)
    g.cyl((0,0,focus+3.285),(0,0,focus+6.926),.154,IRON,8,.077)
    g.cyl((0,0,focus+6.887),(0,0,focus+7.128),.189,NEON,8,.151)
    for i in range(4):
        a=(i+.5)*pi/2
        outer=(10.622*cos(a),10.622*sin(a),curve*10.622**2-.153)
        inner=(.719*cos(a),.719*sin(a),focus+1.762)
        g.cyl(outer,inner,.142,IVORY,9 if g.near else 5,.119)
        if g.mid:
            far=(9.844*cos(a+.161),9.844*sin(a+.161),curve*9.844**2-.084)
            g.cyl(far,inner,.062,IRON,7 if g.near else 4)
            end=(radius*cos(a),radius*sin(a),rise)
            g.cyl(end,add(end,(0,0,.316)),.094,INK,7)
            g.cyl(add(end,(0,0,.31)),add(end,(0,0,.556)),.139,NEON,7)
            g.cyl(lerp(outer,inner,.019),lerp(outer,inner,.084),.206,SALMON_COAT,7)
            if g.near:
                for j in range(1,8):
                    t=j/8
                    g.cyl(lerp(far,inner,t),lerp(outer,inner,t-.086),.033,STEEL,5)
    # Receiver and reflector collision approximate their main walkable silhouette.
    g.solid((0,0,focus+1.448),(1.777,1.818,3.027))
    n=11
    span=2*radius/n
    for i in range(n):
        for j in range(n):
            x,y=(i+ .5-n/2)*span,(j+.5-n/2)*span
            if x*x+y*y>radius*radius:
                continue
            z=curve*(x*x+y*y)-.732
            center=g.at((x,y,z))
            # Axis-aligned slabs preserve the changing tangent along the tilt axis.
            dxdx=abs(g.vec((1,0,2*x*curve))[0])
            dzdx=abs(g.vec((1,0,2*x*curve))[2])
            box=(*center,span*dxdx+.102,span+.036,1.212+.39*span*dzdx)
            g.current.boxes.append([round(v,4) for v in box])

def array_mount(g,z):
    center=(1.174,0,z)
    pitch=35
    vertex=(1.174,0,12.462)
    g.cyl(center,(1.174,0,z+.696),4.817,IRON,44 if g.near else 18,4.527)
    g.cyl((1.174,0,z+.676),(1.174,0,z+.973),4.613,SALMON_COAT,44 if g.near else 18)
    g.solid((1.174,0,z+.474),(8.351,8.514,.943))
    for side in BOTH:
        y=side*2.731
        left=(-1.578,y,z+.913)
        right=(4.124,y,z+.913)
        top=(1.174,y,10.718)
        g.beam(left,top,.894,.888,SEA_COAT,.08)
        g.beam(right,top,.913,.912,SEA_COAT,.08)
        g.box((1.174,y,z+1.176),(6.973,1.081,.524),BONE_COAT,.036)
        g.cyl((1.174,y-.639,10.718),(1.174,y+.639,10.718),.992,IRON,16)
        g.cyl((1.174,y-.681,10.718),(1.174,y+.681,10.718),.763,SALMON_COAT,16)
        g.solid((1.174,y,8.981),(3.941,1.12,4.48))
        if g.mid:
            g.beam(lerp(left,top,.5),lerp(right,top,.5),.576,.293,IVORY)
            for s in BOTH:
                g.cyl((1.174,y+s*.644,10.718),(1.174,y+s*.788,10.718),.526,DARK,14)
            if g.near:
                g.cyl((4.971,side*1.173,z+.781),(2.792,side*1.514,10.891),.286,DARK,12)
                g.cyl((2.978,side*1.471,10.556),(2.116,side*1.629,12.139),.214,STEEL,12)
    g.cyl((1.174,-2.897,10.718),(1.174,2.897,10.718),.653,SEA_COAT,15)
    with g.frame(vertex,pitch=pitch):
        g.cyl((0,0,-2.233),(0,0,-.328),1.704,SEA_COAT,18,2.277)
        reflector(g)

def observatory(g):
    from industry import terminal,server,racks,drums,pipework,door_roller,stillage
    d,w,t=18.363,19.442,.347
    high=5.344
    foundation(g,21.556,22.128,(0,0),BASALT,plaster('89908b'))
    for p in [(-6.811,-3.499,.184),(-5.389,5.494,.184),(1.853,-5.628,.184),
              (3.517,5.974,.184),(6.828,-1.471,.184),(.338,1.471,.188)]:
        g.spot(p)
    if g.mid:
        for s in BOTH:
            g.face((0,s*2.191,FLOOR+.005),(18.227,0,0),(0,.111,0),YELLOW,Z)
            g.face((0,s*2.36,FLOOR+.005),(18.227,0,0),(0,.037,0),WHITE,Z)
    for side,p,yaw,width in elevations(d,w,t):
        g.part(side,'wall')
        with g.frame(p,yaw):
            if side=='front':
                holes=[(0,4.266,FLOOR,3.742),(-6.183,4.633,1.682,3.812),(6.183,4.633,1.682,3.812)]
            elif side=='back':
                holes=[(0,3.776,FLOOR,3.664),(-6.022,4.133,2.539,3.991),(6.022,4.133,2.539,3.991)]
            else:
                holes=[(0,2.803,FLOOR,3.151),(-5.471,4.823,1.829,3.847),(5.471,4.823,1.829,3.847)]
            wall(g,width,high,holes,PLASTER,t,plaster('a3b2b4'),base=(1.129,CONCRETE),
                 stripe=(4.828,.366,SEA_COAT),grid=1.47)
            for h in holes:
                trim(g,h,t,SEA_COAT,IVORY)
                if h[2]>.5 and (side!='west' or h[0]>0):
                    mullions(g,h,t,6,2)
            for s in BOTH:
                y=(width*.5-.397)*s
                g.box((-.239,y,2.771),(.774,.819,5.216),CONCRETE,.061,solid=True)
                if g.mid:
                    g.sign(-.634,y,2.936,.318,4.473,SALMON_COAT)
                    downpipe(g,s*(width*.5-1.016),high)
                    wall_lamp(g,s*(2.577 if side=='front' else 1.93),2.811,AQUA.glow(1.427))
            if side=='front':
                g.box((-.891,0,4.219),(2.521,7.518,.363),SEA_COAT,.057,solid=True)
                g.box((-1.981,0,4.73),(.443,7.383,1.018),SALMON_COAT,.039)
                if g.mid:
                    text(g,-2.212,.653,4.761,'ARRAY 03',.604,BONE_COAT,1.709,2.939,1.15,.101)
                    g.brand(-2.212,-2.817,4.741,.601,BONE_COAT)
                    for s in BOTH:
                        g.box((-1.299,s*3.13,2.211),(.416,.414,4.146),DARK,.024,solid=True)
                        g.sign(-1.516,s*3.13,1.231,.286,.717,YELLOW)
                        if g.near:
                            g.box((-1.338,s*1.323,4.017),(1.365,.143,.066),GLOW,.013)
                            meter(g,s*3.143,1.613)
                with g.frame((t,0,FLOOR),yaw=180):
                    for s in BOTH:
                        counter(g,(-.599,s*5.881,0),4.164,.986,1.192,SEA_COAT,IVORY)
                        terminal(g,(-.623,s*5.541,1.196),1.223)
            elif side=='back':
                for s in BOTH:
                    fanbox(g,(0,s*5.747,1.778),IVORY,1.38)
                    pipework(g,-.211,s*3.082,high-.432,SALMON_COAT)
                with g.frame((t,0,FLOOR),yaw=180):
                    racks(g,(-.675,-5.99,0),5.242,1.152,2.349,2)
                    drums(g,(-.507,5.437,0),5,BLUE)
            elif side=='west':
                slatted_vent(g,-5.478,1.014,3.279,.934,IRON)
                pipework(g,-.196,2.143,high-.462)
                with g.frame((t,0,FLOOR),yaw=180):
                    server(g,(-.441,3.947,0))
                    server(g,(-.441,5.967,0))
                    stillage(g,(-2.296,-4.062,0),2.318,1.617,1.409,TAN)
            else:
                slatted_vent(g,5.523,1.016,3.246,.91,IRON)
                with g.frame((t,0,FLOOR),yaw=180):
                    for s in BOTH:
                        server(g,(-.479,4.279*s,0))
                        server(g,(-.476,6.246*s,0))
                for s in BOTH:
                    x=width*.5+s*2.417
                    for y in (-2.766,2.766):
                        g.box((x,y,2.731),(.745,.734,5.187),SEA_COAT,.039,solid=True)
                        if g.mid:
                            g.box((x,y,1.239),(.802,.794,.641),SALMON_COAT,.012)
    flat(g,20.781,21.621,high-.027,CONCRETE,CONCRETE,SEA_COAT,.446,.379)
    level=high+.425
    array_mount(g,level)
    if not g.mid:
        for s in BOTH:
            g.box((-6.119,s*6.272,level+.118),(3.936,4.514,.236),Mat('233c59',.187,.665,tex=5))
            g.box((7.568,s*6.663,level+.464),(1.524,2.573,.879),IVORY)
    if g.mid:
        for s in BOTH:
            with g.frame((-6.119,s*6.272,level)):
                solar(g,ZERO,2,4,angle=11)
            rooftop_hvac(g,(7.568,s*6.663,level))
            for x in (-5.672,0,5.672):
                ceiling_strip(g,(x,4.536*s,5.233),2.766)
            g.box((0,s*2.766,5.014),(18.439,.734,.628),SEA_COAT,.029)
            with g.frame((0,s*10.212,level),yaw=90):
                rail(g,ZERO,16.932,.857,SALMON_COAT,IRON,True,True)
