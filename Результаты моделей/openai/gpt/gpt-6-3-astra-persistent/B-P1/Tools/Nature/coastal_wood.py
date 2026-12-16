"""Windfalls with fractured end grain, a decayed core and exposed roots."""
from coastal_base import (vec, palette, UP, TRUE_NORTH, mix, unit, cone, sat, rgb,
                          circle, frame, spline, seal, smooth_normals, mottling,
                          BARK, Random, np)

GRAIN = 2
LIME, TANNIN, DAMP, FIBRE, SHADE = palette(0xdacfb8,0x92755b,0x514138,0xd7b88c,0x5c4a40)

# Each fallen stem runs from the hollow seaward end into a broken root ball.
# The shallow centre rests partly in the sand, even after mild ground tilt.
LOGS = [
    ([(-1.61,-.17,.368),(-1.27,-.054,.302),(-.83,.012,.19),(-.39,.086,.181),
      (.02,.074,.21),(.39,.012,.20),(.86,-.072,.281),(1.21,-.062,.314),(1.46,.06,.283)],
     [.256,.247,.233,.18,.21,.17,.205,.28,.198]),
    ([(-.98,.181,.22),(-.75,.074,.23),(-.45,-.027,.255),(-.16,-.061,.312),
      (.134,-.005,.317),(.417,.109,.241),(.62,.117,.226),(.82,.078,.141)],
     [.316,.257,.231,.197,.235,.293,.276,.16])
]

# Width, starting colour, a hand-drawn broken contour and its terminal girth.
# Minor root forks grow from these primary branches at intermediate knots.
BOUGHS = [
    [
        (.156,0xb7aa9a,[(.88,-.08,.27),(1.23,-.27,.39),(1.51,-.39,.58),(1.74,-.55,.62),
                        (1.84,-.63,.69),(2.12,-.72,.651)],.032),
        (.134,0x8c7c6f,[(1.18,-.086,.278),(1.48,-.17,.21),(1.73,-.28,.071),
                        (2.03,-.263,.047),(2.21,-.357,-.064)],.025),
        (.158,0xb8997d,[(1.01,-.08,.296),(1.28,-.026,.482),(1.56,.082,.561),
                        (1.82,.271,.516),(2.07,.42,.552)],.041),
        (.124,0xa49276,[(1.17,.07,.29),(1.41,.295,.187),(1.47,.62,.18),
                        (1.78,.9,.096),(1.92,.98,.15)],.024),
        (.109,0x92867a,[(1.,.04,.308),(1.24,.083,.664),(1.298,-.055,.832),(1.412,-.071,.966)],.038),
        (.111,0xccb59b,[(.81,-.135,.268),(1.033,-.423,.159),(1.209,-.614,.108),
                        (1.386,-.823,-.033)],.023),
        (.094,0xa38972,[(1.33,.038,.27),(1.617,.017,.264),(1.893,.071,.202),(2.44,-.018,.178)],.031),
        (.094,0xad8d76,[(-.39,.07,.186),(-.45,.104,.37),(-.636,.163,.526)],.061),
        (.074,0xb8a893,[(-.931,.017,.207),(-.912,-.138,.256),(-.969,-.334,.312)],.039),
        (.066,0xb29c82,[(.43,.033,.184),(.53,.268,.209),(.63,.421,.11)],.037)
    ],
    [
        (.185,0x918374,[(-.15,-.06,.28),(.16,-.247,.394),(.403,-.367,.636),
                        (.58,-.588,.786),(.76,-.85,.811),(.93,-.963,.891)],.057),
        (.164,0xc0ad8e,[(.19,-.048,.247),(.47,-.166,.196),(.701,-.418,.09),
                        (1.031,-.69,.105),(1.43,-.729,.201)],.048),
        (.146,0xbba082,[(.526,.105,.254),(.737,.23,.514),(.692,.429,.716),
                        (.926,.726,.924),(.974,.761,1.116)],.039),
        (.16,0x887663,[(.177,.105,.234),(.247,.34,.522),(.298,.582,.634),
                       (.12,.786,.796),(.073,.893,.897)],.06),
        (.116,0x9d8a70,[(.32,.08,.28),(.577,.425,.322),(.758,.753,.233),
                        (1.05,1.004,.243),(1.188,1.215,.281)],.04),
        (.117,0xc7b99f,[(.29,.17,.23),(.217,.526,.18),(.029,.76,.047),
                        (-.319,.802,-.028)],.03),
        (.141,0x95816e,[(.606,.061,.162),(.899,-.01,.248),(1.193,.107,.194),
                       (1.516,.03,.067),(1.752,.071,-.081)],.032),
        (.111,0xccb594,[(.49,.018,.213),(.81,.057,.513),(1.054,-.082,.625),(1.221,-.296,.598)],.043),
        (.103,0x897863,[(-.447,-.077,.255),(-.35,-.19,.483),(-.45,-.316,.614)],.049),
        (.097,0xb5a285,[(-.656,.011,.233),(-.763,-.19,.26),(-.955,-.413,.152),
                        (-1.162,-.643,.12)],.036),
        (.094,0xbaa890,[(-.504,.04,.203),(-.659,.293,.372),(-.696,.486,.605)],.022)
    ]
]


def shiver(mesh, heel, tip, wide, deep, stain):
    """Three sharp facets, broken bark on the outside and gold fibres within."""
    corners = [heel-wide-deep*.3, heel+wide, heel-deep, tip]
    for i,contrast in enumerate([1.,.89,.71]):
        a,b = corners[i],corners[(i+1)%3]
        n = unit(np.cross(b-a,tip-a))
        if (corners[(i+2)%3]-a)@n>0.:
            n *= -1.
        mesh.add([a,b,tip],n,[(.21,.38),(.25,.37),(.23,.66)],np.array([stain*.8,stain,
                 mix(stain,FIBRE,.5)*1.12])*contrast,GRAIN,0.,[(0,1,2)],'splinter',.795)


def splinters(mesh, rng, axis, radial, rim, n, size):
    r = rng.uniform
    for _ in range(n):
        k = rng.randrange(len(rim))
        edge = radial[k]
        across = np.cross(edge,axis)
        pos = rim[k]
        length = size*r(.29,1.18)
        heel = pos-(axis*.3+edge*.17)*length
        tip = pos+length*(axis+edge*r(-.34,.085)+across*r(-.11,.13))
        shiver(mesh,heel,tip,across*size*r(.038,.157),edge*size*r(.08,.27),
               mix(LIME,TANNIN,r(.0,.56)))


def broken_end(mesh, base, tangent, radial, rim, depth, width, rng, group, dark=1.):
    """Jagged, decaying sapwood around a darker, recessed hollow."""
    n = len(radial)
    a = circle(n,rng.uniform(0.,2.))
    outline = rim-base
    offset = np.sum(outline*tangent,axis=1)
    transverse = outline-offset[:,None]*tangent
    # Insect damage leaves fingers of wood around an irregular dark cavity.
    radius = sat(width+.091*np.sin(3.*a+.81)+.077*np.sin(5.*a-.1)
                 +.046*np.sin(9.*a+1.3)+.038*np.cos(17.*a))
    shift = (np.cos(a)**2*.075-.114+.060*np.sin(8.*a))*depth
    chamber = base+transverse*radius[:,None]+(offset+shift)[:,None]*tangent
    if mesh.lod==2:
        mesh.disk(base-tangent*.04,rim,tangent,TANNIN*.985,GRAIN,group)
        return
    q = np.array([0.,.11,.29,.45,.53,.74,1.]) if not mesh.lod else np.array([0.,.44,1.])
    grain = np.array([.78,1.17,1.02,.92,1.06,.82,.59] if not mesh.lod else [.91,1.15,.59])
    endgrain = mix(rim,chamber,q[:,None,None])
    angle = radial*np.sin(13.*a)[:,None]
    normal = unit(tangent+angle*.18+radial*(.55-q[:,None,None])*.48)
    stain = np.sin(11.*a+.7)*.14+np.sin(5.*a-.52)*.051
    checks = np.zeros(n)
    if n>=8:
        for i in [1,n//3,n*3//4]:
            checks[i] = -.28
    color = mix(FIBRE,LIME,q[:,None,None]*.81)
    color = color*(grain[:,None]+stain+checks)[:,:,None]*dark
    uv = np.stack(np.meshgrid(np.linspace(.19,1.19,n+1),q*.38),-1)
    mesh.grid(seal(endgrain),seal(normal),uv,seal(color),GRAIN,0.,group,.84)

    q = np.array([0.,.36,.71,1.]) if not mesh.lod else np.array([0.,1.])
    f = q[:,None,None]
    hollow = ((base-tangent*depth*f)+transverse*radius[:,None]*(1.-.41*f)
              +tangent*(offset+shift)[:,None]*(1.-f))
    normal = unit(-radial+tangent*(.28+f*.08))
    color = mix(TANNIN,DAMP*.59,q[:,None,None])*(.94+stain)[None,:,None]*dark
    uv = np.stack(np.meshgrid(np.linspace(.43,1.43,n+1),q*.91),-1)
    mesh.grid(seal(hollow),seal(normal),uv,seal(color),BARK,0.,group)
    mesh.disk(base-tangent*depth,hollow[-1],tangent,DAMP*.43,BARK,group)


def furrow(mesh, rng, xyz, normal, col, start, end, j, crack):
    """Peeled strips, secured at each end and lifted by a few millimetres."""
    r = rng.uniform
    m = end-start+1
    k = (j+1)%xyz.shape[1]
    sub = slice(start,end+1)
    left,right = xyz[sub,j],xyz[sub,k]
    across = right-left
    axis = unit(normal[sub,j]+normal[sub,k])
    t = np.linspace(0.,1.,m)
    shape = np.sin(t*np.pi)**.72
    bite = r(.05,.155) if crack else r(.20,.435)
    widen = (shape*.88+.12)*bite
    u = r(bite,1.-bite)+np.sin(t*7.+rng.random()*4.)*.041
    lift = .00133+.00086*shape if crack else .0012+shape*r(.007,.031)
    if crack:
        points = left[:,None,:]+across[:,None,:]*(u[:,None]+widen[:,None]*[-1.,1.])[:,:,None]
        points += axis[:,None,:]*lift[:,None,None]
        color = mix(SHADE,col[sub,j]*.71,.33)*r(.61,1.12)
        uv = np.stack(np.meshgrid([.3,.34],t*.72),-1)
        mesh.grid(points,axis[:,None,:],uv,color[:,None,:],BARK,0.,'fissure')
    else:
        points = left[:,None,:]+across[:,None,:]*(u[:,None]+widen[:,None]*[-1.,.38,1.])[:,:,None]
        points += axis[:,None,:]*(lift[:,None]*[-.43,1.,-.74])[:,:,None]
        norms = unit(axis[:,None,:]+unit(across)[:,None,:]*np.array([-.56,-.11,.79])[:,None])
        color = col[sub,j]*r(.57,.98)
        colors = mix(color[:,None,:],LIME,np.array([.0,.38,.04])[:,None])
        uv = np.stack(np.meshgrid([.15,.21,.22],t*.83),-1)
        mesh.grid(points,norms,uv,colors,BARK,0.,'flake')


def husk(mesh, kind):
    lod = mesh.lod
    spine, radius = LOGS[kind]
    n = (29,13,7)[lod]
    m = (17,9,6)[lod]
    t = np.linspace(0.,1.,m)
    line = spline(spine,t)
    width = spline(np.asarray(radius)[:,None],t)
    axis,x,y = frame(line,TRUE_NORTH)
    seed = -1.032+.966*kind
    a = circle(n,seed)[None,:]+.245*np.sin(7.*t[:,None]-seed)
    radial = np.cos(a)[:,:,None]*x[:,None,:]+np.sin(a)[:,:,None]*y[:,None,:]
    ribs = (.065*np.cos(4*a-2.*t[:,None]+seed)+.088*np.sin(3*a+seed+2.7*t[:,None])
            +.059*np.sin(8*a+seed+2.1*t[:,None])+.034*np.cos(13*a-seed))
    # A long open check in the upper limb runs with the grain. Warped ends
    # preserve the split silhouette as the longitudinal resolution drops.
    check = np.exp(-.5*((np.cos(a+1.01+.5*seed)+1.)/.043)**2)*cone(.78,.02,t)[:,None]
    ribs -= .169*check
    shear = ((.043*np.sin(a*9.+seed)+.033*np.sin(a*6.)+.041*np.cos(a*11.-seed)+.066*np.sin(a*2.)))
    shear *= (cone(.22,.0,t)+.35*cone(.74,1.,t))[:,None]
    xyz = line[:,None]+radial*((1.+ribs)*width)[:,:,None]+axis[:,None]*shear[:,:,None]
    nrm = smooth_normals(xyz,radial,.14)

    z = xyz[:,:,2]
    sun = sat(.42+.64*nrm[:,:,2])
    grain = mottling(xyz*2.7)
    wrack = sat(.36+grain*.56+sun*.29+np.sin(a*2.-seed+t[:,None]*4.)*.32)
    tint = mix(rgb(0x776b60),rgb(0xc9beac),wrack[:,:,None])
    wet = cone(.22,-.06,z+.053*grain)
    tint = mix(tint,rgb(0x75634e),wet[:,:,None]*.83)
    tone = .90+ribs*.67+sun*.12+grain*.12-.36*check-.23*wet
    color = tint*tone[:,:,None]*(.945 if lod==2 else 1.)*(1.-.058*kind)
    uv = np.stack(np.meshgrid(np.linspace(.25,2.25,n+1),t*(2.14-.73*kind)+.13),-1)
    mesh.grid(seal(xyz),seal(nrm),uv,seal(color),BARK,0.,'log',.79)
    rng = Random(52110+kind*419)
    broken_end(mesh,line[0],-axis[0],radial[0],xyz[0],(.48,.44)[kind],(.58,.47)[kind],rng,'heart')
    if lod==0:
        broken_end(mesh,line[-1],axis[-1],radial[-1],xyz[-1],.21,.36,rng,'heart',.79)
    else:
        mesh.disk(line[-1],xyz[-1],axis[-1],TANNIN*.85,GRAIN,'heart')
    if not lod:
        splinters(mesh,rng,-axis[0],radial[0],xyz[0],15,.176)
        for i in range(63):
            start = rng.randint(0,m-4)
            end = min(start+rng.randint(2,7),m-1)
            j = rng.randrange(n)
            if np.mean(xyz[start:end+1,j,2])>.08:
                furrow(mesh,rng,xyz,nrm,color,start,end,j,i%5>1)


def snapped(mesh, path, width, tip, tint, seed, index, fork=False):
    """Root or bough with uneven gauge and torn, sometimes rotten, ends."""
    lod = mesh.lod
    if fork:
        if lod==2 or (lod==1 and index%3):
            return
        steps = (4,2)[lod]
        n = (5,3)[lod]
    else:
        if lod==2 and index>6:
            return
        steps = ((6 if len(path)>3 else 3), (3 if len(path)>3 else 2), 2)[lod]
        n = (8,5,3)[lod]
    t = np.linspace(0.,1.,steps+1)
    line = spline(path,t)
    axis,x,y = frame(line)
    seedf = seed*.714
    a = circle(n,seedf)[None,:]+.29*np.sin(t[:,None]*3.+seedf)
    radial = x[:,None]*np.cos(a)[:,:,None]+y[:,None]*np.sin(a)[:,:,None]
    taper = tip+(width-tip)*(1.-t)**1.39
    radius = taper[:,None]*(1.+.063*np.sin(a*4.+t[:,None]*2.33)+.11*np.sin(a*3.+seedf)
                            +.08*np.sin(t[:,None]*11.+seedf))
    radius *= (1.,1.058,1.19)[lod]
    offset = tip*(.61*np.cos(a*2.+seedf)+.36*np.sin(a*3.-seedf))*cone(.57,1.,t)[:,None]
    xyz = line[:,None]+radial*radius[:,:,None]+axis[:,None]*offset[:,:,None]
    norms = smooth_normals(xyz,radial,.168)
    grain = mottling(xyz*6.+seedf)
    sun = sat(.51+.57*norms[:,:,2])
    color = mix(tint,LIME,sat(sun*.45+t[:,None]*.16+grain*.41)[:,:,None])
    level = xyz[:,:,2]
    tone = .88+sun*.13+.11*grain-.31*cone(.217,-.06,level)
    shade = color*tone[:,:,None]*(.86 if lod>=2 else .934)
    uv = np.stack(np.meshgrid(np.linspace(seedf%1.,seedf%1.+max(.125,width*3.1),n+1),t*.85+seedf%1.),-1)
    mesh.grid(seal(xyz),seal(norms),uv,seal(shade),BARK,0.,'fork' if fork else 'leg',.81)
    if not lod:
        mesh.disk(line[0],xyz[0],-axis[0],mix(tint,TANNIN,.5)*.8,GRAIN,'heel')
    rng = Random(seed)
    if not lod and not fork and index in (0,2,4,7):
        broken_end(mesh,line[-1],axis[-1],radial[-1],xyz[-1],tip*2.1,.37,rng,'knot',.94)
    else:
        mesh.disk(line[-1],xyz[-1],axis[-1],mix(TANNIN,FIBRE,.74),GRAIN,'stub')
    if not lod and not fork and tip>.021:
        splinters(mesh,rng,axis[-1],radial[-1],xyz[-1],rng.randrange(2,6),tip*1.71)
        if steps>3:
            j = rng.randrange(n)
            furrow(mesh,rng,xyz,norms,shade,1,steps-1,j,False)


def wood(mesh, kind):
    """Generate an individual treefall, including the radial tangle."""
    husk(mesh,kind)
    for i,(width,tint,path,tip) in enumerate(BOUGHS[kind]):
        code = 77221+kind*335+i*41
        path = np.asarray(path)
        tone = rgb(tint)*(1.-.074*kind)
        snapped(mesh,path,width,tip,tone,code,i)
        if i>=7:
            continue
        rng = Random(code+13)
        r = rng.uniform
        for j in range(2 if i<5 else 1):
            t = r(.27,.53) if j==0 else r(.59,.86)
            heel,knee = spline(path,np.array([t,t+.1]))
            axis = unit(knee-heel)
            toward = unit(np.cross(axis,UP if abs(axis[2])<.9 else TRUE_NORTH))
            if rng.randrange(2):
                toward *= -1.
            out = unit(axis*.66+toward*r(.58,.93)+UP*r(-.65,.43))
            reach = r(.29,.64)*(1. if j==0 else .7)
            mid = heel+reach*unit(out+toward*.24)*r(.41,.72)
            toe = heel+reach*unit(out+axis*.35)
            branch = [heel,mid,(mid+toe)*.5+UP*r(-.05,.05),toe]
            gauge = r(.024,.043)*(1.16 if j==0 else .77)
            snapped(mesh,branch,gauge,gauge*r(.16,.53),tone,code+9+j,i*2+j,True)
