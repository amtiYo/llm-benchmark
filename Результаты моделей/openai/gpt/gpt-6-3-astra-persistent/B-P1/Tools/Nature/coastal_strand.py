"""Salt-tolerant grasses and morning glories from the leeward dune edge."""
from math import sin, cos, pi, tau
from random import Random
import numpy as np
from coastal_base import (vec, rgb, palette, angle, side, unit, cone, mix, sat,
                          UP, WIND, frame, spline, BLADE, seal)

RUSH = palette(0x899e68,0x829e5c,0xa7ac64,0x839452,0x839c6b)
DRY = palette(0xd0b577,0xc0ad73,0x9c8955,0xbca265,0xb49a62)
OATS = palette(0xc9a15d,0xe5cc92,0xb68941,0xe3c786)
COPPER = rgb(0x945141)
LEAVES = palette(0x537940,0x6a8f4e,0x547b46,0x78914b,0x6b9044,0x6f934d)
BLOSSOM = palette(0xe989b1,0xe66b9c,0xdf7ec4,0xc963b1,0xee86ae)
VEIN, THROAT, LIP = palette(0xfbbfc9,0x7d2357,0xf5c1dc)
OATS_TUFTS = (
    [(-.31,-.23,.33,.13), (-.55,.07,.45,.16),(-.21,.17,.56,.14),
     (.11,.07,.41,.19), (.55,.07,.28,.11),(.37,-.14,.36,.15)],
    [],
    [(-.39,.12,.33,.14),(-.07,.23,.47,.18),(.39,.21,.36,.11),(.51,-.08,.22,.07)]
)
# Rooted starts and natural ends of creeping stolons. Tips lie in the same
# terrain plane as the grasses, keeping the whole patch slope-aligned.
RUNNERS = (
    [((-.50,-.30),(.43,-.35)), ((.23,.14),(.71,-.20))],
    [((-.21,.0),(-.68,.17)), ((-.21,.0),(.42,.36)),
     ((.09,-.13),(-.64,-.25)), ((.0,-.09),(.67,-.23)),
     ((.0,-.09),(.68,.21)), ((-.37,-.14),(.06,-.44))],
    [((-.29,.0),(.42,-.31)), ((-.29,.0),(-.72,-.31)), ((.33,-.14),(.68,.03))]
)


def plume(mesh,base,axis,height,tint,seed):
    """Sea oats bear flattened spikelets on fine, bending panicles."""
    r = Random(seed).uniform
    b = side(axis)
    along = unit(UP+WIND*r(.12,.47)+axis*.12)
    start = base+UP*height*.62+axis*height*r(.097,.18)
    pivot = start+along*height*.43
    end = pivot+along*.14+WIND*.087
    points = np.array([base,start,pivot,end])
    if mesh.lod==2:
        u = b*.013
        mesh.add([base,pivot-u,pivot+u,end+b*.006],unit(axis+UP*.34),
                 [(.5,.0),(.0,.6),(1.,.6),(.6,1.)],
                 [tint*.51,tint*1.1,tint*1.1,rgb(0xe4cc85)],BLADE,
                 [0.,.24,.24,.31],[(0,1,2),(1,3,2)],'seed')
        return
    if mesh.lod:
        for i in range(2):
            lo = points[i*2]
            hi = points[2+i]
            w0,w1 = ((.006,.004),(.015,.005))[i]
            col = tint*.73 if i==0 else rgb(0xd1b674)
            n = unit(axis+UP*.34)
            mesh.add([lo-b*w0,lo+b*w0,hi+b*w1,hi-b*w1],n,
                     [(0.,0.),(1.,0.),(1.,1.),(0.,1.)],col,BLADE,
                     [.0,.0,.27,.27] if i==0 else [.27,.27,.32,.32],
                     [(0,1,2),(0,2,3)],'seed')
        return
    mesh.tube(points,[.0037,.003,.0024,.0016],
              np.array([tint*.52,tint,rgb(0xe4cc85)]),3,3,'stem',
              tile=BLADE,flex=.31,age='plain')
    for j in range(7):
        t = .672+.054*j
        p = mix(pivot,end,t*3.-2.)
        sign = (-1 if j%2 else 1)
        sprig = unit(b*sign*r(.43,.88)+WIND*.71+UP*r(-.34,.17))
        q = p+sprig*r(.021,.071)
        h = unit(b*sign*.36+WIND*r(.33,.96)-UP*.70)
        right = unit(np.cross(h,along)+b*.2)
        normal = unit(np.cross(h,right))
        tone = OATS[(seed+j)%len(OATS)]
        root = p
        for k in range(3):
            tip = q+h*.021*k
            if k:
                tip += right*.011*(-1 if k==1 else 1)
            mid = mix(root,tip,.53)+UP*.004
            thickness = .0023 if not k else .0104
            mesh.add([root,mid-right*thickness,tip,mid+right*thickness],
                     normal,[(.5,0.),(.0,.5),(.5,1.),(1.,.5)],
                     [tone*.76,tone*.96,tone*1.1,tone*1.04],BLADE,
                     .31*(.544+.456*(t*3.-2.)),[(0,1,2),(0,2,3)],'spikelet')
            root = tip


def tuft(mesh,position,kind,seed):
    lod = mesh.lod
    x,y,height,spread = position
    center = vec(x,y,-.041)
    rng = Random(seed)
    dominant = rng.choice(RUSH if kind==0 else DRY)
    yaw = rng.uniform(.0,pi)
    for j in range((2,3,2)[lod]):
        a = angle(yaw+pi*j/(2 if lod!=1 else 3))
        b = side(a)
        span = spread*(3.25,3.54,4.24)[lod]
        h = height*(.94,1.038,1.093)[lod]
        path = WIND*h*(.41 if kind else .22)+UP*h+side(b)*h*.124
        mesh.card(center+side(b)*.035+UP*.005,b*span,path,dominant*1.14,4,
                  'understory',shape=(2,1) if lod<2 else (1,1),
                  arch=.024,cup=.012,sway=.31,deep=.57,tip=1.16,bias=1.73)
    oats = Random(seed+68)
    for i in range(2 if seed%3==0 else 1):
        a = angle(yaw+1.66*i)
        height1 = height*oats.uniform(1.11,1.47)
        if lod<2 or (i==0 and seed%2):
            plume(mesh,center+a*.071,a,height1,dominant,seed+7*i)
    for i in range((18,4,0)[lod]):
        rng = Random(seed+17*i)
        r = rng.uniform
        phi = i*2.399963+r(-.37,.37)
        a = angle(phi)
        b = side(a)
        age = r(.02,1.)**.62
        q = center+a*spread*age+UP*r(-.021,.006)
        width = r(.0049,.0106)*(1.68 if lod else 1.)
        h = height*r(.71,1.43)*(1.21-.48*age)
        along = a*(.72*age*h)+WIND*(h*r(.13,.41)*(1.54 if kind else 1.))
        bend = r(.38,1.18)*age
        twist = r(-1.06,1.04)
        t = np.linspace(.0,1.,3 if lod else 4+(i%2))
        mid = q+UP*(h*t*(1.+bend*(.66-t)))[:,None]+along*(t**2.25)[:,None]
        tangent,u,v = frame(mid,b)
        across = u*np.cos(twist*t[:,None])+v*np.sin(twist*t[:,None])
        normal = unit(np.cross(tangent,across)+UP*r(.72,1.42))
        leaf = mix(dominant,rng.choice(RUSH),r(.09,.69))
        dry = rng.choice(DRY)
        if i%7==0 or (kind and i%3==1):
            leaf = dry
        shades = mix(leaf*.61,leaf*1.13,cone(.04,.77,t[:,None]))*r(.88,1.13)
        shades = mix(shades,dry*1.18,cone(.56,1.,t[:,None])*r(.23,.82))
        mesh.blade(mid,across,width*(.76+.34*np.sin(pi*t))*(1.-t**2.05),normal,shades,
                   .25*t**1.51,'grass',tilt=.42)


def notched_leaf(mesh,root,along,length,color,seed,runner):
    """Two rounded lobes, a small sinus and the folded central vein."""
    rng = Random(seed)
    r = rng.uniform
    lod = mesh.lod
    if lod==0:
        rim = [(.0,.0),(.04,-.23),(.25,-.37),(.53,-.42),(.83,-.41),
               (.99,-.29),(.98,-.14),(.85,.0),(.984,.17),(.97,.32),
               (.84,.423),(.53,.44),(.23,.39),(.063,.22)]
    elif lod==1:
        rim = [(.0,.0),(.27,-.41),(.83,-.42),(.94,.0),(.84,.42),(.24,.43)]
    else:
        rim = [(.0,.0),(.41,-.43),(1.,.02),(.47,.44)]
    profile = np.array(rim)
    if lod==0:
        profile[1:] *= np.array([[r(.947,1.05),r(.93,1.08)] for _ in profile[1:]])
        if seed%8==4:
            profile[3] *= (1.,.75)
    a = unit(along+UP*r(.14,.55))
    b = unit(side(a)+UP*r(-.27,.28))
    n = unit(np.cross(a,b))
    width = r(.79,1.11)*length
    uv = np.vstack((profile,(.51,0.)))
    u = uv[:,0]
    v = uv[:,1]
    fold = v**2*.46+.37*u*(1.-u)-.085*u+.079*np.sin(u*6.+seed)*v
    p = root+a*(u*length)[:,None]+b*(v*width)[:,None]+n*(fold*length)[:,None]
    normals = unit(n+.27*UP-b*v[:,None]*.86+(u[:,None]-.43)*a*.73)
    tint = color*(.81+.21*u[:,None]+v[:,None]*.21+.116*np.cos(u*7.+seed)[:,None])
    tint[-1] = mix(color,rgb(0xbcca68),.34)
    if not lod and seed%7==3:
        tint[5:7] = mix(tint[5:7],rgb(0xd9a46c),.76)
    uv[:,1] += .5
    if lod==2:
        foot = runner.copy()
        foot[2] = -.035
        p[-1] = foot
        p = np.vstack((p,p[0]+b*.021))
        pigment = np.vstack((tint,tint[0]*.96))
        mesh.add(p,normals[0],np.vstack((uv,(.0,.57))),pigment,BLADE,
                 [.029,.091,.143,.091,.0,.029],[(0,1,2),(0,2,3),(0,4,5)],'glory')
        return
    i = np.arange(len(rim))
    faces = np.stack((i,(i+1)%len(rim),i*0+len(rim)),1)
    mesh.add(p,normals,uv,tint,BLADE,.029+.112*u,faces,'glory')
    if lod==0:
        vein = p[[0,-1,7]]+n*.0007
        edge = b*.00139
        points = np.array([vein[0]-edge,vein[0]+edge,vein[1]-edge,vein[1]+edge,vein[2]])
        mesh.add(points,n,[(0.,0.),(1.,0.),(0.,.5),(1.,.5),(.5,1.)],color*1.34,
                 BLADE,[.029,.029,.086,.086,.124],[(0,1,2),(1,3,2),(2,3,4)],'vein')


def funnel(mesh,stem,toward,scale,seed):
    """Beach morning glory corolla with a dark funnel and five soft pleats."""
    lod = mesh.lod
    rng = Random(seed)
    r = rng.uniform
    tilt = unit(UP+toward*r(.26,.64))
    base = stem + (UP*r(.108,.174)+toward*.044)*scale
    tint = rng.choice(BLOSSOM)
    if seed%6==0:
        tint = mix(tint,rgb(0xffe6f4),.62)
    b = unit(side(toward))
    c = unit(np.cross(tilt,b))
    if lod==2:
        p = base+tilt*.021
        mesh.add([p-b*.071,p+c*.067,p+b*.073,p-c*.054,stem-UP*.027],tilt,
                 [(0.,.5),(.5,1.),(1.,.5),(.5,.0),(.5,.0)],
                 [tint,tint,tint,mix(tint,THROAT,.36),THROAT*.54],BLADE,
                 [.112,.112,.112,.112,0.],[(0,1,2),(0,2,3),(0,3,4)],'corolla')
        return
    n = 10 if not lod else 5
    theta = np.arange(n)*tau/n
    radial = b*np.cos(theta)[:,None]+c*np.sin(theta)[:,None]
    if not lod:
        profile = [(0.,.006),(.033,.014),(.052,.031),(.058,.053)]
        pigment = np.array([rgb(0xd6ac91),THROAT,mix(tint,THROAT,.14),mix(tint,LIP,.37)])
    else:
        profile = [(.0,.006),(.059,.063)]
        pigment = np.array([THROAT,tint*1.12])
    rows = len(profile)
    h,radius = np.asarray(profile).T
    t = np.linspace(0.,1.,rows)
    ridge = (np.cos(theta*5.+.14)-.19)[None,:]*t[:,None]**1.41
    pleat = np.sin(theta*5.+.14)[None,:]
    along = h[:,None]+.004*ridge
    width = radius[:,None]*(1.-.084*ridge)
    pos = base+scale*(radial*width[:,:,None]+tilt*along[:,:,None])
    normals = unit(tilt*(.33+t[:,None,None])-radial*(1.-t[:,None,None]*.85)
                   +np.cross(tilt,radial)*.24*pleat[:,:,None])
    col = pigment[:,None,:]+np.maximum(.0,ridge[:,:,None])*.47*(VEIN-pigment[:,None,:])
    uv = np.stack(np.meshgrid(np.linspace(0.,1.,n+1),t),-1)
    mesh.grid(seal(pos),seal(normals),uv,seal(col),BLADE,.076+.036*t[:,None],'corolla')
    mesh.tube([stem if lod==0 else stem-.064*UP,base],[.004,.003],rgb(0x758047),1,3,'flowerstem',
              tile=BLADE,age='plain',flex=.076)
    if lod==0:
        mesh.disk(base,pos[0],tilt,THROAT,BLADE,'corolla',wind=.076)
        mesh.tube([base+tilt*.009,base+tilt*.041],[.0019,.0012],rgb(0xfae7b6),1,3,
                  'pistil',tile=BLADE,cap=True,wind=.087)


def vine(mesh,begin,finish,seed,bloom_count):
    lod = mesh.lod
    r = Random(seed).uniform
    a = vec(*begin,.002)
    b = vec(*finish,.017)
    axis = unit((b-a)*vec(1.,1.,0.))
    lateral = side(axis)
    line = np.array([a,mix(a,b,.28)+lateral*r(-.112,.106)-UP*.023,
                     mix(a,b,.64)+lateral*r(-.078,.123)+UP*.014,b])
    if not lod:
        mesh.tube(line,[.007,.006,.005,.003],COPPER,7,3,'runner',tile=BLADE,age='plain')
    n = (6,4,3)[lod]
    for j in range(n):
        k = ((0,1,2,3,4,5),(0,2,3,5),(0,2,5))[lod][j]
        leaf_id = seed+83*k
        rng = Random(leaf_id)
        r = rng.uniform
        sign = -1. if k%2 else 1.
        t = r(.109,.174)+.156*k
        root = spline(line,t)
        radial = unit(lateral*sign*r(.51,1.15)+axis*r(-.17,.96))
        q = root+radial*r(.027,.076)+UP*r(.041,.114)
        tint = rng.choice(LEAVES)*r(.83,1.14)
        length = r(.117,.182)*(1.,1.26,1.53)[lod]
        if lod==1:
            anchor = root.copy()
            anchor[2] = -.027
            edge = side(radial)*.005
            mesh.add([anchor-edge,anchor+edge,q+edge,q-edge],unit(radial+UP*.33),
                     [(0.,0.),(1.,0.),(1.,1.),(0.,1.)],mix(COPPER,tint,.67),BLADE,
                     [0.,0.,.029,.029],[(0,1,2),(0,2,3)],'petiole')
        elif not lod:
            mesh.tube([root,q],[.0048,.0034],mix(COPPER,tint,.64),1,3,'petiole',
                      tile=BLADE,age='plain',flex=.029)
        notched_leaf(mesh,q,radial,length,tint,leaf_id,root)
    for j in range(bloom_count):
        rng = Random(seed+1336*j)
        r = rng.uniform
        origin = spline(line,r(.21,.56)+j*.34)
        axis = angle(r(0.,tau))
        funnel(mesh,origin,axis,r(.85,1.23),seed+56*j)


def dune(mesh,kind):
    seed = 193258+kind*181
    for j,position in enumerate(OATS_TUFTS[kind]):
        tuft(mesh,position,kind,seed+337*j)
    for j,(begin,finish) in enumerate(RUNNERS[kind]):
        count = (1,1)[j] if kind==0 else (1,2,1,1,1,1)[j] if kind==1 else (1,1,0)[j]
        vine(mesh,begin,finish,seed+41*j,count)
