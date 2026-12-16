"""The intertidal fringe and the first line of trees above the beach."""
from math import cos, sin, pi, tau
from random import Random
import numpy as np
from coastal_base import (vec, angle, unit, side, rgb, palette, UP, WIND, mix, sat,
                          spline, cone, BLADE, frame)

PHYLLO = pi*(3.-5.**.5)
SOIL, HEART, SALT = palette(0x714431, 0x915e43, 0xa69777)
HAZE = rgb(0x899866)
MANGROVE = palette(0x769352,0x658153,0x789354,0x8b9b54,0x5a8155,0x628452)
GREEN = palette(0x7d9d4c,0x85a449,0x698f48,0x538449,0x7f9b46,0x6b8f4b)
STRAW = palette(0x886042,0x9e8657,0xa48151,0xb8a66c)
BRACE, GRAY = palette(0x9f805f,0x938668)

# Trunk cross-sections, followed by (attachment height, end xyz, lobe radius).
# The lower boughs in the second form reach farther over the channel.
MANGROVE_STEMS = (
    [(-.07, .04,-.60,.129),(.075,.00,.16,.173),(-.01,.04,.68,.213),
     (-.07,.04,1.14,.274),(.025,.00,1.67,.253),(.23,-.07,2.09,.192),
     (.41,-.09,2.56,.177),(.43,.11,3.21,.124),(.69,.12,3.67,.089),(.72,.18,4.26,.039)],
    [(-.14,-.07,-.63,.142),(.055,-.02,.16,.181),(-.09,-.07,.68,.211),
     (.01,-.11,1.11,.287),(.15,.00,1.58,.242),(.38,.09,1.94,.213),
     (.48,.23,2.36,.185),(.73,.18,2.75,.136),(.94,.18,3.28,.071),(1.31,-.27,3.88,.048)]
)
MANGROVE_CROWNS = (
    [(1.27, 2.67,-1.34,2.60,.98), (1.46,-1.82,-1.26,2.85,1.12),
     (1.64, .48,2.36,2.87,1.02), (1.84,2.81,.78,3.33,1.15),
     (2.12,-1.88,.76,3.35,1.07), (2.26,.06,-2.16,3.71,1.08),
     (2.72,-.63,1.86,3.87,1.12), (2.91,2.08,-.87,4.06,1.16),
     (3.25,.04,-.42,4.34,1.04), (3.68,1.05,.72,4.59,1.16)],
    [(1.01, 3.30,-.71,2.23,1.02), (1.12,-1.31,1.08,2.57,.96),
     (1.22,-.03,-2.21,2.34,1.09), (1.35,2.09,2.11,2.46,1.13),
     (1.63,-1.57,-1.07,2.37,1.02), (1.82,2.34,-2.01,2.72,1.12),
     (1.92,-.27,2.05,3.09,1.12), (2.06,3.20,.31,3.28,1.13),
     (2.41,.03,-.43,3.23,1.16), (2.73,1.44,.37,3.73,1.19)]
)


def at(line,z):
    return vec(*(np.interp(z,line[:,2],line[:,i]) for i in range(3)))


def fork(mesh,base,foot,bend,radius,j,seed):
    """Secondary arched roots export to the same wet-silt plane."""
    along = unit((foot-base)*vec(1.,1.,0.))
    elbow = mix(base,foot,.43)+UP*(.24+.15*base[2])+side(along)*bend
    heel = mix(base,foot,.81)+UP*(.25+.15*base[2])+side(along)*bend*.73
    mesh.tube([base,elbow,heel,foot],[radius,radius*.65,radius*.59,radius*.42],
              np.array([HEART,SALT*.88,HEART]),(6,3 if j%2==0 else 0,0,0),
              (5,3,3,3),'rootlets',seed=seed,age='tide',corrugation=.082)


def encrustation(mesh,path,radii,azimuth,seed):
    """Cluster the cream-coloured edges of oyster shells on the lower props."""
    rng = Random(seed)
    r = rng.uniform
    c = palette(0x997d61,0xb6ab87,0x867b65,0xd4c59d)
    t = np.linspace(.46,1.,48)
    p = spline(path,t)
    n = unit(np.gradient(p,axis=0))
    radius = spline(np.asarray(radii)[:,None],t)[:,0]
    ref = np.argmin(abs(p[:,2]-r(.105,.395)))
    for j in range(rng.randrange(5,12)):
        q = min(len(p)-1, max(0, ref+rng.randrange(-4,5)))
        axis = angle(azimuth+r(-1.4,1.4))
        along = n[q]
        normal = unit(axis-along*(axis@along))
        right = unit(np.cross(normal,along))
        size = r(.016,.039)
        center = p[q]+normal*radius[q]*.98
        outer = np.array([center + size*(.68*right*cos(k*1.257)
                          + along*sin(k*1.257)) - normal*size*r(.09,.43) for k in range(5)])
        lift = normal*size*.43
        inner = mix(outer,center+lift,.61)
        pts = np.vstack((outer,inner,center+normal*size*.32))
        normals = unit(pts-center+lift*1.94)
        idx = np.arange(5)
        nxt = (idx+1)%5
        faces = np.vstack((np.stack((idx,nxt,idx+5),1),np.stack((idx+5,nxt,nxt+5),1),
                           np.stack((nxt+5,idx+5,idx*0+10),1)))
        tone = rng.choice(c)
        mesh.add(pts,normals,np.tile((.5,.5),(11,1)),
                 np.vstack((np.tile(tone*.76,(5,1)),np.tile(tone*1.14,(5,1)),tone*.57)),
                 BLADE,.0,faces,'shells')


def rhizophora_roots(mesh,kind,line,seed):
    for j in range(4):
        a = angle(j*1.57+kind*1.94)
        b = side(a)
        mesh.tube([at(line,1.12),a*.19+UP*.67,a*.249+b*.094+UP*.39,
                   a*.371+b*.17+UP*.13,a*.69-UP*.39],[.201,.133,.107,.116,.097],
                  np.array([SALT,HEART,SOIL]),(7,3,0,0),(6,3,3,3),'buttress',
                  age='tide',seed=j,corrugation=.114)
    for j in range(11):
        r = Random(seed+51*j).uniform
        phi = j*tau/11+r(-.19,.17)
        a = angle(phi)
        s = side(a)
        apex = r(.57,1.58) + (.39 if j%3==0 else .0)
        base = at(line,apex)
        span = r(1.02,1.86)+.28*apex
        heel = a*span + s*r(-.34,.34) + UP*r(-.61,-.39)
        radius = r(.094,.139)*(.84+.19*apex)
        sag = r(-.17,.23)
        path=[base,base+a*span*.22+s*sag+UP*r(-.02,.17),
              mix(base,heel,.50)+s*(sag+.092)+UP*(.36+.23*apex),
              mix(base,heel,.74)-s*.08+UP*(.27+.18*apex),
              mix(base,heel,.89)+s*sag*.41+UP*r(.13,.33),heel]
        wood = mix(SALT,HEART,r(.31,.77))
        radii = radius*np.array([1.43,1.,.75,.59,.63,.41])
        mesh.tube(path,radii,
                  np.array([SALT*.91,wood,HEART,SOIL]),
                  (11,5,3 if j%4 else 0,2 if j in (0,4,8) else 0),
                  (8,5,3,3),'props',seed=phi,age='tide',corrugation=.125)
        if mesh.lod==0 and j%4!=3:
            encrustation(mesh,path,radii,phi,seed+1342*j)
        for k in range(1+int(j%3!=1)):
            bend = 1. if k else -1.
            center = spline(path,r(.58,.71) if k else r(.29,.5))
            terminal = heel + s*r(.34,.89)*bend + a*r(-.17,.68)
            fork(mesh,center,terminal,r(-.18,.18),radius*(.54 if k else .71),2*j+k,phi+k)
            if mesh.lod==0 and k and j%2:
                # Small rounded knees recur outside the web of older arches.
                baseline = (terminal+heel)*.5+a*.21
                baseline[2] = -.17
                for m in range(2):
                    q = baseline+s*(m*.31)+a*r(-.16,.16)
                    upper = q+UP*r(.30,.57)+s*.089+a*r(-.13,.09)
                    mesh.tube([q,upper,upper+s*.09+UP*r(-.073,.04),q+s*.235+a*.046],
                              [.033,.026,.030,.039],HEART,7,5,'knees',age='tide',seed=phi+m)


def juvenile(mesh,p,d,scale,tint,seed):
    """A low shoot with opposite pairs of leathery leaves and red buds."""
    r = Random(seed).uniform
    a = unit(d+UP*.34)
    b = unit(side(a))
    stem = p + a*.39*scale
    mesh.tube([p,p+.25*scale*a-UP*.024,stem],[.008,.005,.0028],
              rgb(0x996543),2,3,'shoots',age='plain',flex=.14)
    for i in range(3):
        q = mix(p,stem,.39+.29*i)
        for sign in (-1,1):
            young = (i==2)
            along = unit(a*r(.18,1.)+sign*b*r(.42,1.1)+(UP*.42 if young else -UP*.11))
            right = unit(side(along))
            top = unit(np.cross(along,right))
            length = r(.133,.194)*scale*(.86 if young else 1.)
            t = np.array([0.,.32,.68,1.])
            center = q+t[:,None]*along*length+UP*(length*(.55*t*(1.-t)-.093*t*t))[:,None]
            n = unit(top+(t[:,None]-.46)*.84*along)
            across = unit(right+.15*n*sign*t[:,None])
            width = np.array([.007,.036,.038,.0])*scale
            c = mix(tint,rgb(0xb7bd59),r(.21,.56) if young else r(.0,.13))
            if seed%9==4 and not young and sign==1 and i==0:
                c = rgb(0xcf9938)
            mesh.blade(center,across,width,n,c*(.64+.47*t[:,None]),
                       .103+.22*t,'oval',fold=.17)
    if seed%3==0:
        mesh.tube([stem-a*.019,stem,stem+a*.072+UP*.029],
                  [.009,.013,.002],rgb(0x9b3632),2,4,'buds',tile=BLADE,wind=.14)


def propagules(mesh,origin,axis,seed):
    """Pendulous green propagules at the shaded tips of low boughs."""
    r = Random(seed).uniform
    for i in range(1+seed%3):
        along = unit(axis*.57 + side(axis)*r(-.91,.73) + UP*r(-.3,.22))
        base = origin + along*r(.052,.15)
        point = base+along*.081-UP*.066
        tip = point-UP*r(.227,.39)+along*r(-.07,.04)
        mesh.tube([origin,base,point,mix(point,tip,.45)+along*.019,tip],
                  [.004,.005,.017,.011,.008],
                  np.array([rgb(0x866c42),rgb(0xd5a45c),rgb(0x879941),rgb(0x48713a)]),
                  6,5,'propagules',tile=BLADE,wind=.087,flex=.113,cap=True)
        for k in range(4):
            d = angle(k*pi*.5+seed)
            p = point-.013*UP
            pts = [p-d*.003+side(d)*.012,p-side(d)*.012,p+d*.036+UP*.034]
            mesh.add(pts,unit(d+.75*UP),[(0.,0.),(1.,0.),(.5,1.)],rgb(0xe4cc89),
                     BLADE,.085,[(0,1,2)],'calyx')


def mantle(mesh,center,radial,radius,width,slope,tint,seed,scale):
    """Compound curved surface. Each side leans back towards its own
    trunk, so a branch that looks lush from below also reads from above.
    """
    r = Random(seed).uniform
    lod = mesh.lod
    cols,rows = (3,3) if lod<2 else (2,2)
    u,v = np.meshgrid(np.linspace(-1.,1.,cols),np.linspace(-1.,1.,rows))
    right = side(radial)
    toward = unit(radial+slope*UP)
    along = unit(UP-radial*slope+right*r(-.34,.34))
    offset = center+radial*.27*radius+UP*r(-.18,.16)*radius
    shell = (.28-.27*v*v-.29*u*u+.14*u*v)*radius
    if lod<2:
        shell += .081*radius*np.sin(u*11.+seed+v*6.7)
    point = offset+scale*(right*(u*.50*width)[:,:,None]+along*(v*radius*1.04)[:,:,None]
                          +toward*shell[:,:,None])
    normal = unit(toward+UP*.44+right*(u*.62)[:,:,None]+along*(v*.57)[:,:,None])
    tone = sat(.62+.45*normal[:,:,2]+.086*u-.041*u*v)+.073
    mesh.grid(point,normal,np.stack((u,v),-1)*.5+.5,tint*tone[:,:,None],3,
              .27+.16*v,'crown')


def curl(mesh,center,d,right,reach,tint,seed,sway,tile):
    """Five-point rounded leaf clusters with uneven exposure on each edge."""
    r = Random(seed).uniform
    along = unit(np.cross(d,right))
    right = unit(np.cross(along,d))
    uv = np.array([(0.,0.),(1.,0.),(1.,1.),(0.,1.),(.51,.43)])
    w,v = ((uv-.5)*reach).T
    length = r(.92,1.19)
    span = r(.86,1.17)
    lean = r(-.42,.42)
    arc = np.array([r(-.156,-.043) for _ in range(4)]+[r(.044,.109)])*reach
    p = center + right*(w*span+v*lean)[:,None]+along*(v*length)[:,None] + d*arc[:,None]
    normals = unit(d+UP*.57+right*(w/reach)[:,None]*1.18+along*(v/reach)[:,None]*1.23)
    tint = tint*(.78+.23*normals[:,2]+.051*uv[:,1])[:,None]
    if mesh.lod:
        p = mix(center,p[:4],1.21) + d*reach*.106
        mesh.add(p,normals[:4],uv[:4],tint[:4],tile,sway*(.67+.26*uv[:4,1]),
                 [(0,1,2),(0,2,3)],'spray')
    else:
        mesh.add(p,normals,uv,tint,tile,sway*(.67+.26*uv[:,1]),
                 [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'spray')


def shade_spray(mesh,center,crown,radius,tint,seed,main):
    """Layer folded dense foliage inside the crown, then break the perimeter
    with individual masked branches and paired geometric leaves underneath.
    """
    lod = mesh.lod
    r = Random(seed).uniform
    outward = unit((center-crown)*vec(1.,1.,0.))
    phi = r(.0,tau)
    width = radius*r(1.88,2.23)
    extent = (.81,.898,1.081,1.29)[lod]
    if main and lod==2:
        extent *= 1.05
    for j in range((3,3,3 if main else 2,3 if main else 0)[lod]):
        a = angle(phi+2.059*j+r(-.19,.19))
        slope = (1.42,.51,.73,-.19)[j]+r(-.19,.17)
        mantle(mesh,center,a,radius,width,slope,tint,seed+7*j,extent)
    r = Random(seed+127).uniform
    # Shorter sprays emerge from all heights of each crown lobe. Their
    # outermost points take most of the wind. The long leaves in tile 2
    # break up the edges of the denser rounded leaves inside.
    for j in range((19,8,1 if main else 0,0)[lod]):
        a = angle(phi+j*PHYLLO)
        b = side(a)
        height = r(-.05,.14)+(0.,.61,-.58)[j%3]
        base = center+radius*(a*r(.13,.33)+UP*(height*.31+r(-.18,.18)))
        span = a*r(.65,.97)*(1.-.41*abs(height))+UP*(height+r(-.19,.23))+WIND*.146
        width = unit(b+UP*r(-.65,.69))*r(.63,1.03)
        tint2 = mix(tint,rgb(0xb9ae53),r(.09,.31) if j%13==11 else .0)
        if lod<2:
            axis = unit(a+UP*height*2.7+.097*WIND)
            origin = center+radius*(axis*r(.54,.795)+UP*r(-.103,.091)+WIND*.092)
            axis = unit(axis+width*r(-.67,.62)+UP*r(-.54,.48))
            curl(mesh,origin,axis,width,radius*r(.81,1.12),tint2*r(.94,1.21),
                 seed+j,r(.27,.56),2 if j%5 in (0,2,4) else 3)
            if j in (0,1,2,5,8,10,12,17):
                if j%3==1:
                    span[2] *= .79
                mesh.card(base,width*radius*.79,span*radius*.955,
                          tint2*1.13,2,'periphery',arch=.134*radius,
                          shape=(1,2) if lod==0 else (1,1),sway=.46,deep=.67,tip=1.16)
            continue
        size = 1.49
        mesh.card(base,width*radius*size,span*radius*size,
                  tint2*r(.94,1.19),2 if j%5 in (0,2,4) else 3,'spray',
                  shape=(1,1),
                  arch=.161*radius,sway=r(.41,.736),deep=.63,tip=1.22)
    if lod==0:
        # A low twig projects beyond the masked mass, with a second one on
        # primary boughs. Some carry the next generation of trees.
        for j in range(1+int(main)):
            d = unit(outward+side(outward)*r(-1.3,1.3))
            if j:
                d = side(d)
            tip = center+radius*(d*r(.57,.98)+UP*r(-.87,-.37))
            curve = mix(center,tip,.58)+side(d)*r(-.15,.14)-UP*.06
            mesh.tube([center,curve,tip],[.026,.018,.006],SALT*.82,3,4,'twigs',flex=.1)
            for k in (-1,1):
                q = mix(curve,tip,.67)+k*side(d)*.128+UP*.108
                curl(mesh,q,unit(UP+d*.49+k*side(d)*.58),side(d),
                     .624,tint*1.04,seed+k,.29,2)
            juvenile(mesh,tip,d,r(.81,1.24),tint,seed+j*17)
            if seed%4==0 and j==0:
                propagules(mesh,tip,d,seed)


def mangrove(mesh,kind):
    seed = 53816+kind*2113
    lod = mesh.lod
    trunk = np.array(MANGROVE_STEMS[kind])
    line = trunk[:,:3]
    mesh.tube(line,trunk[:,3],np.array([HEART,SALT*.98,SALT*.94,SALT*.84]),
              (20,9,5,2),(18,9,5,3),'trunk',seed=seed,age='tide',corrugation=.123)
    rhizophora_roots(mesh,kind,line,seed)
    for j,(height,x,y,z,size) in enumerate(MANGROVE_CROWNS[kind]):
        rng = Random(seed+409*j)
        r = rng.uniform
        start = at(line,height)
        stop = vec(x,y,z)
        out = unit((stop-start)*vec(1.,1.,0.))
        s = side(out)
        splay = r(-.29,.29)
        path = [start, mix(start,stop,.18)+s*.12+UP*.122,
                mix(start,stop,.45)+s*splay+UP*r(-.36,.19),
                mix(start,stop,.74)-s*.11-UP*.12,stop]
        scale = .94 if height<2.8 else .63
        mesh.tube(path,np.array([.152,.118,.089,.059,.013])*scale,SALT*.92,
                  (8,4,2 if j<7 else 0,1 if j<4 else 0),(7,4,3,3),'boughs',seed=j+2.38,age='tide',flex=.084)
        if j in (0,2,3,4):
            # Long descending aerial roots spring directly from the lateral
            # limbs. One fork grows from each while it is still above mud.
            collar = spline(path,.51)
            foot = (collar+out*r(.27,.76)+s*r(-.13,.37))*vec(1.,1.,0.)-UP*.57
            arc = [collar,collar+out*.152-UP*.29,mix(collar,foot,.46)+s*.084,
                   mix(collar,foot,.72)-s*.06,foot]
            mesh.tube(arc,[.083,.062,.047,.051,.035],
                      np.array([SALT,HEART,SOIL]),(10,4,0,0),(6,3,3,3),'props',
                      seed=j+2.,age='tide')
            fork(mesh,spline(arc,.56),foot+s*r(.38,.66),-.084,.042,j,j*.83)
        tint = mix(rng.choice(MANGROVE),HAZE,.14)*(.86+.039*z)
        shade_spray(mesh,stop,start,size,tint,seed+j*101,True)
        for k in range(2):
            orig = spline(path,r(.38,.66))
            offset = s*(1. if k else -1.)*size*r(.64,1.18)
            q = mix(orig,stop,r(.53,.98))+offset+UP*r(-.23,.38)
            joint = mix(orig,q,.61)+out*.136-UP*.078
            mesh.tube([orig,joint,q],[.058,.039,.012],SALT*.87,
                      (4,2,0,0),(5,3,3,3),'limbs',seed=j*.87+k,flex=.11)
            if lod<3:
                shade_spray(mesh,q,orig,size*r(.69,.96),mix(tint,rng.choice(MANGROVE),.36),
                            seed+12+j*101+k*7,False)

# Terminal heads of a high, repeatedly forked screw pine and a lower,
# one-sided specimen from the seaward end of the windbreak.
SCREW_STEMS = (
    [(-.09,-.01,-.53,.152),(-.04,-.01,.12,.171),(.03,.0,.61,.189),
     (.06,.05,1.08,.193),(.18,.03,1.43,.178),(.17,.0,1.76,.15),(.47,.08,2.24,.146),
     (.65,.04,2.81,.128),(1.05,.14,3.38,.103),(1.23,.37,4.16,.101)],
    [(-.11,.03,-.52,.184),(.03,.0,.20,.205),(.13,-.04,.69,.216),
     (.22,-.03,1.04,.191),(.36,.03,1.38,.15),(.82,.11,1.78,.149),
     (1.51,.21,2.11,.14),(1.97,.38,2.51,.121),(2.36,.30,2.94,.104),
     (2.78,.14,3.38,.092)]
)
SCREW_FORKS = (
    [(1.37, .31,-1.13,2.74,1.41), (1.91,-.76,.68,3.24,1.33),
     (2.29,1.68,.90,3.26,1.36), (2.87,1.96,-.62,3.55,1.24)],
    [(1.17,.54,1.14,2.36,1.32), (1.63,.98,-1.39,2.32,1.41),
     (1.96,1.08,.61,3.22,1.32), (2.34,2.74,-.88,2.78,1.17)]
)


def fruit(mesh,head,seed):
    """Pendant fruit with tightly packed, prismatic keys."""
    if mesh.lod>2:
        return
    rng = Random(seed)
    r = rng.uniform
    offset = vec(-.21,-.23,-.52)
    axis = unit(vec(.063,-.11,-1.))
    center = head+offset
    mesh.tube([head,head+vec(-.16,-.16,-.14),center-axis*.105],[.034,.022,.029],
              rgb(0x998945),(4,3,1),(5,4,3),'fruit',tile=BLADE,wind=.057)
    spine = center+np.linspace(-.19,.19,7)[:,None]*axis
    radii = np.array([.038,.106,.13,.142,.135,.101,.027])
    hue = np.array([rgb(0x6a7630),rgb(0xb17929),rgb(0x9b491e),rgb(0x9d4c24),rgb(0x5e642e)])
    if mesh.lod:
        hue = mix(hue,rgb(0xd38c35),.41)
    mesh.tube(spine,radii,hue,(6,4,2),(10,7,4),'fruit',tile=BLADE,cap=True,wind=.057,age='plain')
    if mesh.lod:
        return
    for j in range(5):
        h = j*.173+.14
        count = (6,8,9,8,6)[j]
        for k in range(count):
            theta = k*tau/count+.45*(j%2)
            along = unit(angle(theta)-axis*(angle(theta)@axis))
            out = unit(along+axis*(h-.51)*2.)
            b = unit(np.cross(axis,out))
            c = np.cross(out,b)
            base = spline(spine,h)+along*(spline(radii[:,None],h)[0]-.009)
            span = tau*radii[j+1]/count
            shade = rng.choice(palette(0xc57232,0xc7602a,0xd58432,0xd89534,0xbc6224))
            shade = mix(shade,rgb(0x849044),1.26*abs(.42-h))
            rad = np.arange(6)*tau/6
            breadth = b[None,:]*(np.cos(rad)*span*.64)[:,None] + c[None,:]*(np.sin(rad)*.047)[:,None]
            top = base+out*r(.018,.029)
            p = np.vstack((base+breadth,top+breadth*.94,top+out*.009))
            n = unit(p-base+out*.017)
            ids = np.arange(6)
            nxt = (ids+1)%6
            tri = np.vstack((np.stack((ids,nxt,ids+6),1),np.stack((nxt,nxt+6,ids+6),1),
                             np.stack((ids+6,nxt+6,ids*0+12),1)))
            colors = np.vstack((np.tile(shade*.82,(6,1)),np.tile(shade*1.08,(6,1)),shade*.52))
            mesh.add(p,n,np.tile((.5,.5),(13,1)),colors,BLADE,.057,tri,'keys')


def sheaths(mesh,head,axis,seed):
    """Split remnants of individual leaves clasping the upper branch."""
    rng = Random(seed)
    r = rng.uniform
    for i in range(12):
        a = angle(i*PHYLLO+r(-.1,.1)+seed)
        out = unit(a-axis*(a@axis))
        along = unit(np.cross(axis,out))
        pivot = head-axis*(.044+i*.022)
        edge = r(.086,.119)
        p = pivot+out*edge
        span = r(.047,.079)
        tint = mix(rng.choice(STRAW),rgb(0x70783e),r(.09,.42))
        split = r(.038,.081)
        verts = [p-out*.052-axis*.049-along*span*.54,
                 p-out*.043-axis*.056+along*span*.67,
                 p-out*.013-along*span,
                 p+out*.017,
                 p-out*.015+along*span,
                 p+axis*split-along*.031,
                 p+axis*split*.61+along*span*.71]
        norm = unit(np.asarray(verts)-pivot+out*.023)
        color = tint*np.array([.57,.72,.84,1.,.79,1.3,1.14])[:,None]
        mesh.add(verts,norm,np.tile((.5,.5),(7,1)),color,BLADE,.059,
                 [(0,1,3),(3,2,0),(1,3,4),(2,3,5),(5,3,6),(6,3,4)],'sheaths')


def teeth(mesh,mid,across,widths,normal,tint,wind):
    # Fine light-catching marginal spines on mature leaves.
    for i in range(1,len(mid)-2):
        side_sign = 1. if i%2 else -1.
        edge = across*side_sign
        border = mid+edge*widths[:,None]-.234*normal*widths[:,None]
        v = border[i+1]-border[i]
        for offset in (.16,.54):
            root = border[i]+v*offset
            tip = root+v*.061+edge[i]*.0083
            mesh.add([root-edge[i]*.003,root+v*.038-edge[i]*.002,tip],normal[i],
                     [(0.,0.),(.0,1.),(1.,.5)],tint,BLADE,wind[i]+offset*(wind[i+1]-wind[i]),
                     [(0,1,2)],'spines')


def rosette(mesh,head,stemdir,reach,seed,kind):
    """Spiral strap leaves grown along circular arcs, youngest in the center.
    A twist around each evolving tangent flashes the pale keel in the sun.
    """
    lod = mesh.lod
    rng = Random(seed)
    count = rng.randint(55,65)
    sweep = .31 if kind else .235
    sun = rng.choice(GREEN)
    if lod==0:
        sheaths(mesh,head,stemdir,seed)
    if lod==3:
        for j in range(2):
            a = angle(j*1.12+seed)
            span = a*reach*1.41
            vec_up = UP*reach*1.18+side(a)*(.34 if j else -.37)
            mesh.card(head-vec_up*.54+WIND*.16,span,vec_up,sun*1.14,7,
                      'plume',sway=.38,deep=.83,tip=1.09)
        mesh.card(head-reach*vec(.0,.69,-.11)+WIND*.21,reach*vec(1.43,0.,0.),
                  reach*vec(.0,1.38,.0),sun,7,'plume',sway=.38,deep=1.,tip=1.04)
    for i in range(count+14):
        old = i>=count
        if lod==1 and i%5==1:
            continue
        if lod==2 and i%3!=0 and (i%16!=1 or old):
            continue
        if lod==3 and i%6!=0:
            continue
        rng = Random(seed*163+i*7)
        r = rng.uniform
        age = min(1.,i/(count-1.))
        theta = i*PHYLLO+r(-.16,.16)+seed*.713
        a = angle(theta)
        b = side(a)
        length = reach*r(.82,1.28)*(.78+.36*sin(pi*age))
        shift = r(-.17,.17)
        tilt = r(-.10,.14)+.13*stemdir@a
        start = 1.468-.92*age+tilt
        stop = 1.29-3.25*age**.72+r(-.57,.34)
        thickness = r(.038,.062)
        tint = mix(sun,rng.choice(GREEN),.71)
        tint = mix(tint,rgb(0xc3ca54),.62*cone(.32,.0,age))
        tint *= 1.04-.23*age
        if old:
            start = r(-.65,.24)
            stop = r(-2.31,-1.34)
            length = reach*r(.38,.84)
            tint = rng.choice(STRAW)*r(.74,1.04)
        elif age>.84:
            tint = mix(tint,rgb(0x958047),r(.0,.53))
        length *= (1.,1.02,1.03,1.04)[lod]
        thickness *= (1.,1.31,2.29,3.34)[lod]
        seg = (6 if old else 7,3,2,1)[lod]
        t = np.linspace(.0,1.,seg+1)
        pitch = mix(start,stop,t)
        if abs(start-stop)<.005:
            x = t*np.cos(pitch)
            z = t*np.sin(pitch)
        else:
            x = (np.sin(pitch)-sin(start))/(stop-start)
            z = (cos(start)-np.cos(pitch))/(stop-start)
        base = head+a*r(.022,.061)+stemdir*(.022-.153*age-.13*int(old))
        drift = (t*t*(sweep if not old else .067)+.069*t)[:,None]*WIND
        mid = base+length*(a*x[:,None]+UP*z[:,None]+b*(shift*(t*t*t))[:,None]+drift)
        tangent,u,v = frame(mid,b)
        twist = r(-.81,.94)*t**1.48
        across = u*np.cos(twist[:,None])+v*np.sin(twist[:,None])
        normal = unit(np.cross(tangent,across))
        widths = thickness*(.64+.37*np.sin(t*pi))*(1.-t**2.75)
        widths[0] = thickness*(.76 if lod<3 else 1.)
        cut = cone(.78,1.,t)
        shade = .61+.53*cone(.0,.66,t)-.038*t
        shade += .067*np.sin(t*11.+theta*2.7)+.032*np.cos(t*23.+theta*.73)
        colors = tint*shade[:,None]
        # Salt scorch dries one edge before the leaf bends to the ground.
        if old or (i%6==4 and age>.27):
            colors = mix(colors,rng.choice(STRAW),cut[:,None]*r(.55,.87))
        elif i%9==2:
            colors = mix(colors,rgb(0xb9ab5d),cut[:,None]*.32)
        movement = .059+(r(.28,.55) if not old else .24)*t**1.34
        group = 'skirt' if old else 'blade'
        mesh.blade(mid,across,widths,normal,colors,movement,group,
                   fold=(.234 if not old else .14) if lod==0 else .0,
                   ridge=1.16 if not old else 1.08,tilt=.25)
        if lod==0 and not old and i%5==1:
            teeth(mesh,mid,across,widths,normal,mix(tint,rgb(0xe4c984),.72),movement)


def pandanus(mesh,kind):
    seed = 1261+kind*841
    lod = mesh.lod
    body = np.array(SCREW_STEMS[kind])
    line = body[:,:3]
    tint = np.array([BRACE,GRAY*.94,GRAY,GRAY*.92,rgb(0x8c854c)])
    mesh.tube(line,body[:,3],tint,(47,13,5,3),(13,7,5,3),'trunk',
              scars=.066 if lod==0 else .0,age='strand',seed=seed,flex=.059,
              corrugation=.056,cap=lod<2)
    for j in range(9):
        r = Random(seed+1134*j).uniform
        phi = j*tau/9+r(-.21,.19)
        a = angle(phi)
        end = a*r(.52,1.11)+side(a)*r(-.19,.17)+UP*r(-.64,-.37)
        base = at(line,r(.66,1.67))
        width = r(.061,.098)
        path=[base,mix(base,end,.22)+a*.13+UP*r(.02,.13),
              mix(base,end,.49)+a*.11+side(a)*.07,
              mix(base,end,.77)+a*.055,end]
        radius = width*np.array([1.37,1.,.87,.75,.49])
        mesh.tube(path,radius,np.array([GRAY,BRACE,BRACE*.9,rgb(0x9c7058)]),
                  (9,4,2 if j%2==0 else 0,1 if j%3==0 else 0),
                  (7,4,3,3),'braces',seed=phi,age='strand',corrugation=.071)
        if j%2==0 and lod<2:
            start = spline(path,r(.27,.50))
            q = end+side(a)*r(.17,.51)+a*.13
            mesh.tube([start,mix(start,q,.44)+UP*.15,q],[width*.64,width*.53,width*.29],
                      BRACE,(5,2),(5,3),'roots',age='strand',seed=j)
    rosette(mesh,line[-1],unit(line[-1]-line[-2]),1.68 if not kind else 1.47,seed,kind)
    for j,(height,x,y,z,reach) in enumerate(SCREW_FORKS[kind]):
        r = Random(seed+j*23).uniform
        base = at(line,height)
        stop = vec(x,y,z)
        along = unit((stop-base)*vec(1.,1.,0.))
        path=[base,mix(base,stop,.3)-UP*.11- WIND*.09,
              mix(base,stop,.64)+along*.14+side(along)*r(-.22,.21)-UP*.21,
              stop-WIND*.116-UP*.26,stop]
        mesh.tube(path,[.145,.112,.104,.096,.082],tint,(18,5,2,1),(9,5,3,3),
                  'boughs',scars=.069 if lod==0 else .0,age='strand',seed=j+.2,flex=.059)
        rosette(mesh,stop,unit(stop-path[-2]),reach,seed+j*521+1,kind)
        if j==kind:
            fruit(mesh,stop,seed+21)
