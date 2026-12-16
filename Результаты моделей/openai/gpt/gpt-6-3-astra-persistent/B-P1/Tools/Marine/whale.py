"""Sculpt an adult humpback, calf, jointed tail and paired long flippers.

+X toward the rostrum. The origins of adjacent tail sections are the three
pitch hinges in MarinePoses.h. Each end sweeps onto the same ellipsoid.
"""
from surface import *

DERMIS = Surface('29353d', .31, .015, tex=0, scale=.77)
SLATE = WET.hue('202c36')
SHADE = WET.hue('38464e')
FAWN = WET.hue('ae9681')
RIDGE = WET.hue('697574')
PALE = WET.hue('c6c7b9')
GUM = WET.hue('10191e')
BARNACLE = Surface('b7ad92',.54,.034,tex=0)
BASAL = Surface('625640',.51,.03,tex=0)

# Pivot X, pivot Z, vertical radius, transverse ratio, neutral seam X, overlap.
JOINTS = (
    (-2.836,.043,.962,.817,-3.067,.202),
    (-4.489,.013,.567,.644,-4.648,.147),
    (-5.869,-.003,.274,.793,-5.900,.085),
)

# Cross-sections carry width, dorsal height, ventral height and angle of
# the mouth line through the rostrum. The flanks flatten around the jaw.
PROFILE = [
    (-6.77,.052,.044,-.066,-.009),(-6.43,.154,.117,-.158,-.009),
    (-6.08,.214,.189,-.223,-.006),(-5.86,.224,.27,-.281,-.004),
    (-5.62,.222,.319,-.317,.003),(-5.26,.253,.393,-.388,.007),
    (-4.99,.276,.458,-.443,.011),(-4.64,.350,.558,-.530,.013),
    (-4.24,.461,.667,-.625,.020),(-3.88,.554,.755,-.701,.027),
    (-3.54,.651,.835,-.781,.035),(-3.07,.766,.977,-.891,.043),
    (-2.81,.821,1.046,-.951,.044),(-2.28,.941,1.177,-1.035,.031),
    (-1.68,1.042,1.294,-1.123,.013),(-.96,1.138,1.341,-1.201,-.012),
    (-.29,1.182,1.352,-1.273,-.041),(.54,1.203,1.335,-1.320,-.064),
    (1.22,1.198,1.311,-1.328,-.089),(1.89,1.148,1.276,-1.283,-.111),
    (2.43,1.093,1.164,-1.218,-.122),(2.81,1.061,1.087,-1.155,-.110),
    (3.15,1.017,1.000,-1.078,-.103),(3.50,.982,.833,-1.031,-.127),
    (3.90,.916,.684,-.960,-.162),(4.36,.855,.561,-.881,-.173),
    (4.78,.795,.471,-.823,-.149),(5.14,.718,.425,-.761,-.103),
    (5.56,.634,.385,-.661,-.039),(5.92,.557,.348,-.551,.004),
    (6.28,.451,.306,-.426,.036),(6.53,.351,.251,-.313,.044),
    (6.70,.226,.183,-.192,.042),(6.794,.113,.108,-.064,.037),
    (6.824,.036,.069,-.010,.034),(6.83,.012,.049,.016,.034),
]
GUIDE = PchipInterpolator(np.array(PROFILE)[:,0],np.array(PROFILE)[:,1:],axis=0)


def dimensions(x,section):
    width,top,belly,mouth=np.moveaxis(GUIDE(x),-1,0)
    # Both overlapping caps are circular in the plane of the bend. Inner
    # margins taper slightly so a narrow moving seam has no coincident faces.
    for index in (section-1,section):
        if not 0<=index<len(JOINTS): continue
        cx,cz,r,ratio,cut,lip=JOINTS[index]
        side=-1. if index==section else 1.
        fade=side*(x-cut)/lip
        influence=ease(-2.15,-.29,fade)
        vanish=ease(-.1,1.,fade)
        height=np.sqrt(np.maximum(.001,r*r-(x-cx)**2))*(1.-.026*vanish)
        width=mix(width,height*ratio,influence)
        top=mix(top,cz+height,influence)
        belly=mix(belly,cz-height,influence)
        mouth=mix(mouth,cz,influence)
    return width,top,belly,mouth


def trunk(x,t,section,calf=False,lod=0,paint=False):
    """t runs around a section from the ventral midline toward the right eye."""
    x,t=np.broadcast_arrays(x,t)
    width,top,bottom,lip=dimensions(x,section)
    snout=ease(2.46,3.54,x)
    if calf:
        baby=ease(-2.71,-.32,x)
        width=width*(1.+.046*baby)
        bottom=bottom*(1.+.047*baby)
        top=top*(1.+.036*baby)
    raw=t
    # The grooves widen over the throat pouch and converge unevenly under
    # the chin. Sample in the fabric parameter before moving the vertices.
    if section==0:
        area=ease(-.96,.28,x)*ease(6.76,6.12,x)*ease(1.434,1.203,np.abs(t))
        t=t+area*(.023*np.sin(1.27*x+4.18*t)+.014*np.cos(1.96*x-7.18*t)
              -.054*t*ease(3.88,5.94,x)+.018*np.sin(2.94*t+x*.349))
    c=np.cos(t)
    sine=np.sin(t)
    a=np.abs(t)
    offset=a-pi*.5
    strength=ease(2.955,3.19,x)*ease(6.835,6.664,x)
    # The lower jaw projects past a recessed mouth crease. Eyes sit
    # immediately beyond its corner under a roll of muscle.
    radius=np.abs(sine)**(1.-.135*snout)
    radius*=1.+strength*(.046*gauss((offset+.144)/.161)-.071*gauss(offset/.038)
                       -.032*ease(-.05,.08,offset))
    seat=gauss((x-2.861)/.139)
    radius-=seat*.044*gauss((offset-.05)/.084)
    radius+=seat*.021*gauss((offset-.163)/.09)
    y=width*radius*np.sign(sine)
    top_curve=(-np.minimum(c,0.))**(1.-.116*snout)
    z=lip+(top-lip)*top_curve+(bottom-lip)*np.maximum(c,0.)
    # Broad axial ridges, one above the flukes and one on the rostrum.
    z+=.058*gauss((pi-a)/.186)*ease(-.9,-2.16,x)*ease(-2.88,-2.23,x)
    z+=.050*gauss((pi-a)/.117)*ease(3.13,3.69,x)*ease(6.79,5.72,x)
    z+=.054*gauss((x-3.116)/.263)*gauss((pi-a)/.252)
    if section in (1,2):
        ridge=ease(-3.05,-3.46,x)*ease(-5.94,-5.55,x)
        z+=ridge*(.051*gauss((pi-a)/.26)-.023*gauss(a/.34))
    # Twenty-one pleats converge towards the chin and fade at the navel.
    groove=gauss(np.sin(raw*8.*pi)/(.414+.071*np.sin(x*.96+4.46*t)))
    throat=ease(-1.04,.46,x)*ease(6.743,6.034,x)*ease(1.426,1.21,a)
    if section==0:
        weight=.96+.126*np.sin(x*.76+6.84*raw)+.077*np.cos(4.38*x+3.46*raw)
        depth=throat*groove*weight*(.025 if lod<2 else .009 if lod==2 else 0.)
        y-=depth*sine
        z+=depth*c
        wobble=(grain(x*3.27,y*5.31,z*4.29,10+int(calf))
                *ease(-2.71,-1.73,x)*ease(6.78,5.,x)*.0071)
        z-=wobble*c
        y+=wobble*sine
    p=combine(x,y,z)
    if not paint: return p
    # The irregular pale field is an individual marking. Keep the crease
    # dark on either flank and grade blue-black along the back.
    seed=21 if calf else 13
    broad=grain(x*2.35,y*2.95,z*3.84,seed)
    medium=grain(x*7.9,y*9.41,z*8.29,seed+7)
    fine=grain(x*27.4,y*30.6,z*23.4,seed+13)
    dust=grain(x*63.1,y*44.6,z*65.4,seed+29)
    dapple=broad*.63+medium*.35+fine*.27+dust*.122
    color=tint([27,37,44],[44,56,64],ease(2.43,.42,a))
    baby=ease(-2.75,-1.6,x) if calf else np.zeros_like(x)
    color+=baby[...,None]*np.array([13,15,19])
    color+=(dapple*13.9)[...,None]
    line_width=.32+gauss((x-.48)/1.44)*.59+.157*gauss((x-4.9)/.71)
    if calf:
        line_width=.26+gauss((x-1.33)/2.07)*.56
    line_width+=.138*dapple+.064*medium
    pale=ease(-.071,.044,line_width-a)*ease(-2.65,-1.4,x)*ease(5.76,3.92,x)
    pale+=ease(-.86,-1.36,-a)*gauss((x-4.82)/1.65)*ease(.31,.96,dapple)*.26
    rim=gauss((offset+.132)/.111)*strength
    chin=ease(5.5,6.49,x)*ease(1.68,1.07,a)
    pale=np.maximum(pale,chin*ease(-.86,.57,medium+.51*broad))
    pale=np.maximum(pale,rim*ease(-.26,.54,broad+.43*medium)*.78)
    ivory=tint([138,147,146],[210,214,199],np.clip(.62+.43*dapple,0.,1.))
    color=tint(color,ivory,np.clip(pale,0.,1.))
    color*=1.-(throat*groove*(.43 if lod<2 else .23))[...,None]
    color*=1.-(.61*strength*gauss(offset/.041))[...,None]
    color+=((.33+.67*strength)*rim*13.)[...,None]
    # Scattered, healed pinprick marks fade along the flexible rear margin.
    speck=ease(.67,.96,fine+.48*medium)*ease(1.5,3.7,x)
    color+=((18.+22.*dust)*speck)[...,None]
    rough=np.clip(.319+.089*broad+.045*medium+.033*fine+.048*pale,.197,.49)
    return p,color,rough


def rings(lod,section):
    if section==0:
        parts=(
            (-3.269,-2.82,-2.32,-1.29,-.46,.86,1.8,2.52,2.735,2.96,3.21,3.56,4.14,
             4.86,5.78,6.04,6.31,6.45,6.59,6.704,6.785,6.823),
            (-3.269,-3.13,-2.92,-2.63,-1.81,-.98,0.,1.,1.75,2.66,2.94,3.18,3.61,4.35,
             4.91,5.46,6.07,6.32,6.51,6.69,6.79,6.826))
        if lod<2:
            x=np.unique(np.r_[parts[1],np.linspace(-3.27,6.824,88 if lod==0 else 43),
                              np.linspace(2.53,3.54,16 if lod==0 else 5)])
            x=x[np.r_[True,np.diff(x)>.011]]
        else:
            x=np.array(parts[0])
            if lod==2: x=np.unique(np.r_[x,[-3.13,-2.97,-1.86,.31,1.33,2.11,3.32,3.84,4.45,5.29]])
        if lod<3:
            quarter=np.arange(0.,1.376,.125/(5 if lod==0 else 4 if lod==1 else 2))
            detail=[1.418,1.453,1.494,1.533,1.553,pi*.5,1.588,1.614,1.653,1.695,1.761,1.833]
            if lod==2: detail=[1.47,pi*.5,1.667]
            angle=np.r_[quarter,detail,np.linspace(1.912,pi,[24,14,7][lod])]
            t=np.r_[-angle[-1:0:-1],angle[:-1]]
        else:
            t=np.linspace(-pi,pi,24,endpoint=False)
    else:
        rear,front=JOINTS[section],JOINTS[section-1]
        x=np.linspace(rear[4]-rear[5],front[4]+front[5],[23,14,9,6][lod])
        t=np.linspace(-pi,pi,[42,26,16,10][lod],endpoint=False)
    return x[:,None],t[None,:]


def dorsal(m,lod):
    # A shallow hump flows into a low swept dorsal fin. The hooked trailing
    # edge arches over a small notch. The cut varies along the span.
    spine=[
        (.934,-3.008,-1.433,.198), (1.091,-2.899,-1.395,.201),
        (1.182,-2.778,-1.413,.177), (1.261,-2.695,-1.536,.142),
        (1.321,-2.658,-1.771,.106), (1.394,-2.684,-2.088,.079),
        (1.465,-2.764,-2.309,.065), (1.559,-2.869,-2.558,.049),
        (1.621,-2.928,-2.737,.029), (1.628,-2.938,-2.856,.015)]
    z=np.r_[np.linspace(.946,1.321,[8,5,4,3][lod],endpoint=False),
            np.linspace(1.321,1.626,[16,10,6,4][lod])][:,None]
    t=np.linspace(0,2*pi,[26,18,12,7][lod],endpoint=False)[None,:]
    back,front,width=sample(spine,z)
    x=back+.5*(front-back)*(1.+np.cos(t))
    y=width*np.sin(t)*(1.+.26*np.cos(t))+.018*ease(1.21,1.64,z)
    p=combine(x,y,z)
    mottled=grain(x*7.9,y*7.1,z*9.81,31)
    light=ease(1.087,1.44,z)*gauss((x-front)/.13)
    color=np.array([28,38,44])+(13.*mottled+31.*light)[...,None]
    skin(m,p,color,.255+.03*mottled)


def collar_normals(m,start,origin=(0.,0.,0.)):
    # The rotating caps are surfaces of revolution about +Y. Their exact
    # gradient is independent of the motion or resolution of the next link.
    v=m.v[start]
    x,y,z=(v[:,:3]+np.asarray(origin)).T
    for px,pz,r,k,x0,lip in JOINTS:
        d=abs(x-x0)/lip
        a=ease(1.93,.84,d)
        if not np.any(a):continue
        n=unit(combine(x-px,y/(k*k),z-pz))
        v[:,3:6]=unit(tint(v[:,3:6],n,a))
        color=tint([38,50,59],[29,39,47],ease(-.79,.68,n[:,2]))
        v[:,12:]=tint(v[:,12:],color,a*.943)
        v[:,8]=mix(v[:,8],.317,a*.974)


def growth(m,x0,t0,surface,calf,r,lod,lip,rng):
    # A shallow pad extrapolates the local face of the jaw. The outer
    # vertices sit below that face. The inner rings swell and taper down
    # around a pinhole rather than forming a spherical cap.
    p=surface(x0,t0)
    n=normal(surface,x0,t0)
    basis0=basis(n)
    direction=basis0[:,2]
    twist=rng.uniform(-.645,.645)
    shape=rng.uniform(.814,1.26)
    count=11 if lod==0 else 7
    a=np.linspace(0.,2*pi,count,endpoint=False)[None,:]
    radius=np.array([1.51,1.176,.866,.526,.223,.118] if not lod else [1.32,.82,.39,.166])[:,None]
    h=np.array([-.283,.024,.185,.434,.582,.555] if not lod else [-.231,.194,.537,.543])[:,None]
    wobble=1.+.118*np.cos(3.67*a+twist)+.097*np.sin(2.*a+twist*.84)
    off_y=r*shape*(np.cos(a+twist)*radius*wobble+h*.27)
    off_z=r*(np.sin(a+twist)*radius*wobble-h*.29)*(.73 if lip else .96)
    offset=np.expand_dims(off_y,2)*basis0[:,1]+off_z[...,None]*direction
    spread=np.linalg.norm(offset,axis=2)/r
    axial=(h*(1.+.077*np.sin(3.*a+twist))-.041*spread*spread)*r
    pos=p+offset+axial[...,None]*n
    _,color,_=trunk(x0,t0,0,calf,lod,True)
    base=np.array([36.,47.,52.]) if not lip else np.array([53.,63.,67.])
    color=mix(color,base,.43)
    tone=1.+.154*grain(off_y*28.,off_z*33.,axial*41.,int(x0*689.))
    tone*=1.+.24*gauss((spread-.201)/.19)
    hue=color[None,None,:]*tone[...,None]
    h=pos[-1].mean(axis=0)
    idx=len(m.v)
    skin(m,pos,hue,.34 if not lip else .393,caps=False)
    m.v[idx][:(count+1)*2,3:6]=unit(m.v[idx][:(count+1)*2,3:6]+n*1.1)
    spot(m,h,n,np.array([.037,.19,.15] if not lod else [.07,.265,.252])*r,
         GUM,n=6 if not lod else 4,h=3)
    return n,h


def barnacle(m,p,n,r,rng):
    # Concentric dilated rim, calcareous ribs and a dark recessed throat.
    # Large examples have a bony, crenellated carina around the opening.
    count=9 if r>.026 else 6
    factor=rng.uniform(.77,1.21,count)
    direction=basis(n)
    t=np.arange(count)*2*pi/count
    profiles=[]
    for height,rad in [(-.39,.93),(.21,1.),(.74,.67),(.91,.48),(.82,.31),(.34,.26)]:
        yz=rad*np.column_stack((np.cos(t),np.sin(t)))*factor[:,None]
        h=height+.12*np.sin(3*t+r*76.)
        profiles.append(np.column_stack((h,yz)))
    arr=np.array(profiles)
    p3=np.einsum('ij,klj->kli',direction,arr)*r+p
    tone=np.array([[87,76,52],[119,101,77],[188,175,141],[203,195,169],[91,82,66],[47,42,37]])
    hue=tone[:,None,:]*(.86+.11*np.sin(t*3.+r*17.)[None,:,None])
    skin(m,p3,hue,.48,BARNACLE,caps=False)
    spot(m,p+n*r*.34,n,np.array([.073,.32,.32])*r,BASAL,n=6,h=3)


def knobs(m,lod,calf):
    if lod>1:return
    rng=np.random.default_rng(4137 if calf else 4572)
    def surface(x,t):return trunk(x,t,0,calf,lod)
    points=[]
    for i,x in enumerate((3.75,4.099,4.373,4.681,4.976,5.234,5.527,5.88,6.239,6.523)):
        points.append((x,pi, .065+.021*cos(i*.75),False))
    for side in (-1,1):
        for i,x in enumerate((3.44,3.86,4.257,4.667,5.013,5.405,5.868,6.187,6.41,6.58)):
            points.append((x,(1.93+.225*ease(3.43,6.4,x))*side,.071+.018*sin(3.*x),False))
        for i,x in enumerate((3.28,3.64,4.035,4.408,4.843,5.263,5.53,5.83,6.07,6.32,6.53,6.684)):
            points.append((x,(1.45-.173*ease(4.44,6.73,x))*side,.052+.021*cos(1.4*x),True))
    for i,(x,t,r,lip) in enumerate(points):
        if (lod and i%2) or (i>1 and i%11==7): continue
        x+=rng.uniform(-.084,.053)
        t+=rng.uniform(-.085,.087)
        if t>pi:t-=2*pi
        r*=rng.uniform(.65,1.11)*(.761 if calf else 1.)
        n,crown=growth(m,x,t,surface,calf,r,lod,lip,rng)
        if lod or calf or not (rng.random()<.32 or (lip and x>5.71)): continue
        tangent=basis(n)
        for j in range(rng.integers(1,5)):
            a=rng.uniform(0.,2*pi)
            scale=.14+.36*rng.random()
            q=np.array([.83,scale*cos(a),scale*sin(a)])
            barnacle(m,crown+tangent@(q-[.83+scale*scale*.43,0,0])*r,
                     unit(tangent@q),rng.uniform(.008,.025),rng)


def eyes(m,lod,calf):
    for side in (-1,1):
        x=2.851
        a=side*(pi*.5+.053)
        pos=trunk(x,a,0,calf,lod)
        facing=unit(np.array([.079,.993*side,.052]))
        with m.at(pos*1000.,basis(facing)):
            m.ball((26,0,0),(47,157,86),SLATE,12 if lod==0 else 8,6,.86)
            m.ball((58,0,-1),(27,91,49),GUM,12 if lod==0 else 8,5,.79)
            m.ball((68,0,1),(24,49,39),EYE,14 if lod==0 else 8,6)
            if lod==0:
                iris=Surface('594432',.17,.23,tex=5)
                m.ball((88,-4,1),(6.1,26,22),iris,12,5)
                m.ball((92,-5,2),(4.1,21,15),EYE,13,5)
                m.ball((96,3,7),(1.2,6,4.1),GLINT,9,4)
                for k in (-1,1):
                    h=1. if k==1 else .68
                    curve=[(42,-132,4),(67,-74,34*k*h),(78,-15,47*k*h),(73,54,41*k*h),
                           (57,94,17*k),(40,148,5)]
                    m.pipe(curve,[15,15,12,13,13,7],SHADE if k==1 else SLATE,8,samples=10)

        # The paired nares sit in a bow-shaped raised breakwater.
        path=[]
        for q in np.linspace(-1.,1.,11):
            a=side*(pi-.059-.074*(1.-q)*.5)
            path.append(trunk(3.113+.146*q,a,0,calf,lod))
        path=np.array(path)
        width=.008+.064*(1.-np.linspace(-1.,1.,len(path))**2)**.78
        line(m,path+[0,0,.002],width*.62,GUM,n=9,up=(0,0,1),flat=.224)
        if lod==0:
            for lip in (-1,1):
                ridge=path.copy()
                ridge[:,1]+=side*lip*width*.673
                ridge[:,2]-=lip*width*.087
                line(m,ridge,width*.411,SHADE,n=8,up=(0,0,1),flat=.62)


def scrapes(m,calf):
    if calf:return
    rng=np.random.default_rng(8063)
    xs,ts=rings(0,0)
    # Follow the same two triangles per cell as the base mesh. Barycentric
    # interpolation keeps pale scars just above the wet surface even where
    # the longitudinal profile bends sharply.
    grid=m.v[0].reshape(len(xs),ts.size+1,-1)
    def project(x,t):
        i=np.searchsorted(xs[:,0],x)-1
        j=np.searchsorted(ts[0],t)-1
        u=((x-xs[i,0])/(xs[i+1,0]-xs[i,0]))[:,None]
        v=((t-ts[0,j])/(ts[0,j+1]-ts[0,j]))[:,None]
        a=np.maximum(0.,1.-u-v)
        b=np.maximum(0.,u+v-1.)
        value=(a*grid[i,j]+b*grid[i+1,j+1]+(v-b)*grid[i,j+1]+(u-b)*grid[i+1,j])
        return value[:,:3],unit(value[:,3:6])
    # Thin parallel scrape marks settle onto the body's own curvature.
    # Direction, spacing and fading vary from one small cluster to another.
    for side in (-1,1):
        for a,b,da,db,pale in [(1.812,1.82,.38,.148,.69),(-1.9,1.68,.64,.084,.44),
                               (3.47,2.14,.28,-.163,.58),(.054,2.417,.63,.156,.52),
                               (4.39,1.133,.51,.21,.97),(-.61,.80,.53,-.243,.85)]:
            if side<0 and rng.random()<.32:continue
            u=np.linspace(0.,1.,41)
            shift=rng.uniform(-.34,.34)
            direction=rng.uniform(-.3,.3)
            for i in range(rng.integers(2,5)):
                s=u*rng.uniform(.64,1.04)
                x=a+da*s+shift+i*.009
                t=(b+(db+direction)*s+i*.032+.016*np.sin(s*pi))*side
                p,n=project(x,t)
                w=rng.uniform(.0028,.0057)*(.32+.68*np.sin(u*pi))
                tangent=unit(np.gradient(p,axis=0))
                offset=unit(np.cross(n,tangent))*w[:,None]
                center=p+n*.00052
                ribbon=np.stack((center-offset,center+offset),axis=1).reshape((-1,3))
                k=2*np.arange(len(u)-1)
                faces=np.stack((k,k+2,k+1,k+1,k+2,k+3),axis=1).reshape((-1,3))
                mat=PALE.tint(pale*rng.uniform(.56,1.03))
                m.add(ribbon*1000.,faces,mat,np.repeat(n,2,axis=0),ribbon[:,[0,2]]*1000.,
                      np.repeat(.34+.68*np.sin(u*pi)*rng.uniform(.76,1.,size=len(u)),2))


def body(m,lod,calf):
    x,t=rings(lod,0)
    skin(m,*trunk(x,t,0,calf,lod,True),mat=DERMIS)
    collar_normals(m,0)
    dorsal(m,lod)
    if lod<2:
        eyes(m,lod,calf)
        knobs(m,lod,calf)
    if lod==0:
        scrapes(m,calf)
        if not calf:
            rng=np.random.default_rng(6928)
            def surface(x,t):return trunk(x,t,0)
            for x0,a0 in [(6.33,-.74),(6.47,.52),(6.464,-.24),(6.152,.97),(5.902,-1.21)]:
                for i in range(rng.integers(2,7)):
                    x=x0+rng.uniform(-.067,.095)
                    a=a0+rng.uniform(-.135,.121)
                    barnacle(m,surface(x,a),normal(surface,x,a),rng.uniform(.013,.034),rng)


def tail(m,lod,section):
    x,t=rings(lod,section)
    p,c,r=trunk(x,t,section,False,lod,True)
    cx,cz=JOINTS[section-1][:2]
    p-=np.array([cx,0.,cz])
    skin(m,p,c,r,mat=DERMIS)
    collar_normals(m,0,(cx,0.,cz))


def flukes(m,lod):
    root,cz=JOINTS[2][:2]
    x=np.linspace(-6.707,-5.815,[22,15,8,5][lod])[:,None]
    t=np.linspace(-pi,pi,[36,24,16,12][lod],endpoint=False)[None,:]
    p,c,r=trunk(x,t,3,False,lod,True)
    p-=np.array([root,0.,cz])
    skin(m,p,c,r,mat=DERMIS)
    collar_normals(m,0,(root,0.,cz))
    # Leading and trailing edges have different curvature, with serrations
    # along the trailing edge and a deep, narrow notch at the centre.
    outline=[
        (0.,-.876,.219,.153,.018),(.057,-1.013,.228,.151,.009),
        (.134,-1.082,.229,.148,-.013),(.413,-1.078,.195,.139,-.039),
        (.72,-1.014,.125,.129,-.053),(1.03,-.924,.047,.115,-.047),
        (1.41,-.839,-.056,.098,-.019),(1.636,-.81,-.144,.087,.013),
        (1.987,-.801,-.291,.067,.048),(2.195,-.821,-.411,.053,.067),
        (2.43,-.854,-.613,.031,.103),(2.53,-.853,-.756,.015,.118),
        (2.56,-.846,-.821,.007,.123)]
    y=np.linspace(-2.56,2.56,[161,95,47,27][lod])[:,None]
    q=np.abs(y)
    front_count,under_count=[(11,25),(8,15),(6,9),(4,6)][lod]
    t=np.r_[np.linspace(0.,pi,front_count,endpoint=False),
            np.linspace(pi,pi*2,under_count,endpoint=False)][None,:]
    trailing,front,thick,c=sample(outline,q)
    s=.5+.5*np.cos(t)
    w=ease(.03,.143,q)*ease(2.56,2.23,q)
    notch=gauss((y-1.071)/.054)+.81*gauss((y+.653)/.066)+1.2*gauss((y+1.883)/.028)
    zigs=.017*np.cos(34.15*q+2.7*np.sin(y*5.19))+.008*np.sin(68.*q+1.62*y)+.069*notch
    x=mix(front,trailing,s)+w*zigs*s**7
    z=c+thick*np.sin(t)*(1.-.219*np.cos(t))+.024*np.sin(s*pi*1.3)*w
    p=combine(x,y,z)
    pattern=grain(x*3.23,y*4.11,z*4.42,8)
    fine=grain(x*14.63,y*18.77,z*12.01,17)
    mottle=pattern+.37*fine
    streak=ease(.06,.3,q)*ease(2.56,2.35,q)
    white=ease(.027,.237,s+.147*mottle)*ease(1.,.844,s+.105*mottle)*streak
    ink=.92*gauss((y-.55+x*.58)/.127)+.51*gauss((y+1.712)/.23)
    ink+=.56*gauss((.461-s)/.29)*gauss((y-1.865)*7.9)*(.93+.4*fine)
    ink+=.53*gauss((s+.35*y-.16)/.11)*gauss((y+1.08)*3.1)
    ink+=.42*gauss((s+.21*y-.51)/.082)*gauss((y+1.23)*3.2)
    white*=ease(-.081,-.32,np.sin(t))
    white*=ease(1.02,.66,ink-.44*mottle)
    dark=np.array([31,42,48])+(11.*pattern+4.3*fine)[...,None]
    ivory=np.array([182,190,181])+(18.*mottle)[...,None]
    color=tint(dark,ivory,white)
    skin(m,p,color,.309+.053*pattern,mat=DERMIS)


def flipper(m,lod,side):
    plan=[
        (-.368,-.198,.054,.121,.011),(-.19,-.28,.208,.185,.008),
        (.027,-.351,.313,.228,.009),(.25,-.418,.402,.225,.025),
        (.58,-.539,.493,.194,.071),(.956,-.586,.524,.172,.129),
        (1.396,-.621,.503,.163,.164),(1.753,-.573,.441,.149,.153),
        (1.995,-.587,.367,.135,.112),(2.27,-.67,.268,.127,.046),
        (2.628,-.78,.136,.112,-.012),(3.036,-.888,-.047,.098,-.051),
        (3.466,-.959,-.264,.078,-.143),(3.8,-1.003,-.44,.061,-.217),
        (4.05,-.958,-.61,.043,-.239),(4.172,-.889,-.705,.026,-.241),
        (4.219,-.816,-.789,.007,-.234)]
    y=np.linspace(-.368,4.219,[105,63,34,19][lod])[:,None]
    t=np.linspace(0,pi*2,[32,20,14,9][lod],endpoint=False)[None,:]
    back,front,width,dz=sample(plan,y)
    s=.5+.5*np.cos(t)
    leading=0.
    # Tubercles flatten and get closer together along the distal edge.
    # Small asymmetries preserve the soft silhouette as the flippers twist.
    bumps=((.462,.061,.132),(.867,.082,.139),(1.387,.089,.147),(1.863,.074,.162),
           (2.332,.079,.157),(2.77,.061,.141),(3.119,.067,.112),
           (3.467,.047,.128),(3.758,.046,.094),(3.986,.024,.069),(4.113,.016,.043))
    for center,radius,span in bumps:
        offset=side*.013*sin(8.82*center)
        strength=1.+side*.13*cos(4.06*center)
        leading=leading+radius*strength*gauss((y-center-offset)/span)
    ripple=ease(.13,.55,y)*ease(4.2,3.74,y)
    flap=.023*np.sin(15.62*y+1.013*np.sin(4.17*y))+.008*np.sin(33.1*y+side*.37)
    x=mix(front,back,s)+leading*(1.-s)**3 + ripple*flap*s**7
    z=dz+width*np.sin(t)*(1.-.232*np.cos(t))+.066*(.5-s)*ripple-.029*np.sin(2*pi*s)*ripple
    p=combine(x,y,z)
    variant=29 if side==1 else 17
    broad=grain(x*3.12,y*3.16,z*8.,variant)
    fine=grain(x*16.98,y*17.65,z*9.3,variant-2)
    mask=.61*broad+.42*fine+.42*np.sin(2.2*y+4.1*s)
    belly=ease(.142,-.34,np.sin(t))
    margin=ease(.33,.16,s+.101*mask)
    wash=ease(.66,.93,mask+.20*y+margin*.73+belly*.88)
    ivory=ease(.06,.85,y+.16*mask)*np.maximum(wash,belly*.84)
    ivory=np.maximum(ivory,.67*ease(3.66,4.16,y+.14*mask))
    pale=np.array([191,200,192])+(22.*broad+14.*fine)[...,None]
    dark=np.array([31,44,52])+(13.*broad+5.6*fine)[...,None]
    color=tint(dark,pale,ivory)
    with m.at(scale=(1,side,1)):
        skin(m,p,color,.311+.052*broad+.063*ivory,mat=DERMIS)
        if lod==0:
            rng=np.random.default_rng(614+side)
            for center,_,_ in bumps:
                if rng.random()<.39:continue
                i=np.argmin(abs(y[:,0]-center))
                j=int(rng.choice((15,16,17)))
                at=p[i,j]
                n=unit(np.cross(p[i,j+1]-p[i,j-1],p[i+1,j]-p[i-1,j]))
                for _ in range(rng.integers(1,5)):
                    barnacle(m,at+[0,rng.uniform(-.062,.062),rng.uniform(-.014,.014)],n,
                             rng.uniform(.009,.027),rng)


def build(stage=False,samples=48):
    parts=(
        ('humpback',body,False),('calf',body,True),
        ('peduncle',tail,1),('stock',tail,2),
        ('flukes',flukes),('flipper_l',flipper,-1),('flipper_r',flipper,1))
    for name,make,*args in parts:
        for lod in range(4):
            m=Mesh(lod)
            make(m,lod,*args)
            save(m,name,lod,min(samples,[56,30,18,9][lod]),.176,.415,stage=stage)


if __name__=='__main__':
    build(stage=True,samples=22)
