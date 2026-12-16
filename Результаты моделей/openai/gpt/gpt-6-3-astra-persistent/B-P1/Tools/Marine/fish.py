"""Four tropical reef fishes, from body cross-sections and fin rays.

The caudal peduncles have a shallow double overlap with the articulated
tail. Shapes are in mm here, converted to metres for the skin helpers.
"""
from surface import *

SCALES = Surface('cdd8d8', .344, .145, tex=0, scale=7.6)
MEMBRANE = Surface('bac8bb', .365, .088, tex=5)
BLACK = np.array([14.,20.,29.])
CHALK = np.array([217.,221.,201.])
BUTTER = np.array([252.,197.,35.])
FIRE = np.array([242.,58.,16.])
DEEP = np.array([26.,69.,164.])
AQUA = np.array([31.,157.,217.])
EYES = [(76,19,6.9),(78,16,7.4),(46,10,5.1),(98,10,9.78)]
HINGE = [(-116,6),(-111,2),(-71,4),(-124,2)]

# Axial station, half breadth, dorsal surface, ventral surface.
BODY = [
    [(-121,3.8,13,-1),(-113,6.6,19,-6),(-101,11,30,-17),(-83,15,45,-35),
     (-55,19,63,-55),(-25,22,76,-73),(2,23,82,-76),(21,24,79,-71),
     (42,23.5,73,-62),(62,21,62,-49),(77,17,47,-36),(89,13,27,-29),
     (99,10,5,-24),(112,7,-4,-23),(128,5.9,-9,-24),(136,3,-14,-21)],
    [(-116,4.4,11,-7),(-106,6.9,17,-12),(-94,9.3,25,-20),(-75,13.3,39,-32),
     (-45,17.4,51,-47),(-12,21,57,-56),(16,23,57,-54),(42,22,51,-48),
     (64,18.1,43,-39),(81,15.2,32,-31),(95,11,15,-24),(107,8.2,1,-17),
     (116,6.3,-4,-14),(119,3,-7,-12)],
    [(-74,3.6,11,-3),(-67,5.7,14,-7),(-52,9.1,21,-14),(-37,12,29,-24),
     (-19,14,34,-32),(0,15.7,36,-35),(18,15.4,34,-33),(33,14,29,-27),
     (45,11.4,22,-19),(57,7.3,8,-11),(64,5.8,3,-9),(68,2.4,-1,-6)],
    [(-129,5.5,12,-8),(-115,8.8,18,-12),(-92,12,25,-20),(-62,16,35,-29),
     (-29,20,42,-39),(-3,23,45,-44),(28,24.3,43,-45),(61,22,37,-39),
     (83,18,32,-31),(106,12.9,22,-23),(127,7.8,12,-13),
     (144,4.9,6,-6),(149,2,2,-1)],
]

# The following are the rays defining each free fin margin.
DORSAL = [
    [(-124,43),(-114,64),(-98,76),(-68,88),(-46,94),(-18,112),
     (1,132),(16,127),(35,102),(46,78),(57,63)],
    [(-104,38),(-99,49),(-84,59),(-58,65),(-23,69),(5,69),(31,65),(51,56),(65,44)],
    [(-69,17),(-66,25),(-53,32),(-34,37),(-19,41),(-1,43),(16,40),(31,31)],
    [(-111,24),(-96,33),(-72,38),(-43,47),(-22,53),(-1,67),(17,63),(35,41)],
]
ANAL = [
    [(-117,-24),(-104,-48),(-86,-63),(-54,-74),(-22,-81),(3,-82),(18,-73)],
    [(-102,-26),(-93,-38),(-73,-49),(-49,-57),(-21,-65),(3,-64),(21,-53)],
    [(-68,-8),(-62,-18),(-43,-30),(-24,-37),(-5,-41),(12,-34)],
    [(-105,-17),(-91,-27),(-63,-38),(-48,-48),(-31,-39)],
]
# Height relative to the tail joint, trailing edge, leading edge, thickness.
CAUDAL = [
    [(-41,-66,-63,.7),(-35,-62,-46,1.3),(-21,-54,-21,1.6),(-9,-47,3,2.5),
     (0,-44,11,5.2),(9,-48,2,2.5),(24,-56,-23,1.5),(39,-66,-49,1.2),(44,-68,-65,.64)],
    [(-42,-66,-64,.7),(-36,-62,-46,1.4),(-23,-58,-22,1.7),(-12,-54,0,3.2),
     (1,-51,12,5.7),(12,-54,0,3.),(22,-56,-21,1.7),(37,-61,-45,1.3),(43,-66,-64,.61)],
    [(-20,-29,-26,.46),(-17,-34,-15,.82),(-10,-36,-4,1.36),(-5,-38,3,2.2),
     (0,-38,8,3.6),(5,-37,4,2.2),(11,-35,-6,1.32),(17,-32,-17,.94),(20,-26,-24,.49)],
    [(-53,-78,-74,.62),(-44,-69,-53,1.4),(-21,-44,-17,2.4),(-10,-32,4,3.2),
     (1,-25,12,6.1),(12,-35,1,3.3),(24,-48,-19,2.1),(46,-72,-58,1.3),(56,-80,-77,.65)],
]

PROFILES=[PchipInterpolator(np.array(p)[:,0],np.array(p)[:,1:]) for p in BODY]


def dimensions(k,x):
    return np.moveaxis(PROFILES[k](np.clip(x,BODY[k][0][0],BODY[k][-1][0])),-1,0)


def breadth(k,x,z):
    half,top,bottom=dimensions(k,x)
    v=(2.*z-top-bottom)/(top-bottom)
    return half*np.maximum(0.,1.-v*v)**.47


def band(u,r,w):
    return ease(r+w,r-w,np.abs(u))


def pattern(k,x,z,lod,fin=False):
    """Pattern in anatomical space. Bands curve around the cheek and taper
    with the body instead of following the seams of the mesh."""
    x,z=np.broadcast_arrays(x,z)
    if k==0:
        edge=(1.61,4.1,6.,7.6)[lod]
        first=x-(55.+.48*z+.00034*z*z)
        last=x-(-59.+.22*z+.00225*z*z)
        mask=band(first,18.+5.*gauss((z+15.)/39.),edge)
        second=band(last,18.4+3.1*gauss((z-21.)/48.),edge)
        ivory=tint([183,202,195],CHALK+16.,ease(-79.,62.,z))
        yellow=ease(-35.,-67.,x)*ease(-68.,-19.,z)+.19*ease(63.,96.,x)
        color=tint(ivory,BUTTER,yellow)
        dark=tint(BLACK,[23,32,37],.47+.41*np.cos(.147*z+.174*x))
        color=tint(color,dark,np.maximum(mask,second))
        amber=ease(83.,105.,x)*ease(130.,116.,x)*band(z+12.,13.,5.)
        color=tint(color,[247,145,44],amber)
        color=tint(color,BLACK,ease(125.,132.,x))
        if fin:
            streamer=ease(89.,126.,z)*ease(-67.,-13.,x)
            color=tint(color,[237,237,214],streamer)
    elif k==1:
        edge=(2.1,3.2,4.8,6.)[lod]
        color=tint([38,133,217],[33,64,165],ease(-40.,55.,z))
        field=((x+13.)/94.)**2 + ((z-25.+.036*x)/25.6)**2
        palette=ease(1.089,.94,field)
        void=((x+11.)/54.)**2+((z-23.+.052*x)/12.)**2
        palette*=ease(.812,1.141,void)
        orbit=gauss((x-77.)/17.)*gauss((z-19.)/13.)
        trunk=band(z-11.-.087*(x+53.),13.5,edge)*ease(-39.,-82.,x)
        neck=band(z-11.-.037*x,6.4,edge)*ease(17.,-19.,x)*ease(-94.,-73.,x)
        color=tint(color,[8,13,28],np.maximum.reduce((palette,trunk,orbit,neck)))
        yellow=ease(6.,-2.,x+79.+2.73*np.abs(z-2.))
        color=tint(color,BUTTER,yellow)
        if fin:
            margin=ease(56.,65.,np.abs(z))
            color=tint(color,[18,33,73],margin)
    elif k==2:
        edge=(.92,1.49,2.44,3.6)[lod]
        wash=gauss((x+4.)/46.)*gauss(z/20.)
        color=tint([221,47,19],[250,151,31],wash)
        color=tint(color,[219,46,16],ease(15.,53.,x))
        spot=((x-17.+z*.034)/6.)**2+((z-3.)/16.8)**2
        bars=ease(1.34,.73,spot)
        for cx,top,base,r in [(1.,30.,-19.,2.8),(-12.,28.,-16.,2.5),
                              (-25.,23.,-14.,2.6),(-37.,19.,-13.,2.3),(-48.,13.,-10.,1.7)]:
            centre=cx-.072*z+.00182*z*z
            stripe=band(x-centre,r,edge)*ease(base,base+6.,z)*ease(top,top-5.,z)
            bars=np.maximum(bars,stripe)
        color=tint(color,[28,20,25],bars)
        if fin:
            edge=ease(-16.,-41.,x)
            striae=ease(-.5,.57,np.cos(.76*z+.25*x))
            color=tint(color,tint([25,22,34],[58,101,223],striae),edge)
    else:
        color=tint([220,159,150],[182,198,200],ease(-38.,-16.,z))
        color=tint(color,[57,95,119],ease(-4.,46.,z))
        amber=ease(-35.,-106.,x)*ease(-10.,27.,z)
        color=tint(color,[237,185,44],amber)
        line=band(z-8.-.015*x,2.1,2.7)*ease(87.,7.,x)
        color=tint(color,[128,187,209],line*.64)
        if fin:
            color=tint(color,[227,190,69],ease(-71.,-98.,x)*ease(9.,39.,z))
            color=tint(color,[184,92,77],ease(-18.,-34.,z))
    return color


def stations(profile,n):
    t=np.linspace(0.,len(profile)-1,n)
    return np.interp(t,np.arange(len(profile)),np.array(profile)[:,0])


def refine(m,idx,k,steps,lod):
    """Split only the body edges crossed by a band of pigment. Each side
    shares its new edge vertices, keeping the skin continuous and smooth."""
    base=sum(map(len,m.v[:idx]))
    size=len(m.v[idx])
    p=m.v[idx]
    faces=m.t[idx]-base
    for level in range(steps):
        sides=np.stack((faces,np.roll(faces,-1,1)),axis=2).reshape((-1,2))
        edges,include=np.unique(np.sort(sides,axis=1),axis=0,return_inverse=True)
        a,b=p[edges[:,0]],p[edges[:,1]]
        change=np.linalg.norm(a[:,12:]-b[:,12:],axis=1)
        reach=np.linalg.norm(a[:,:3]-b[:,:3],axis=1)
        selected=(change>(178 if lod else 76 if level==0 else 109))&(reach>.00166)
        if not np.any(selected):break
        pairs=edges[selected]
        avg=.5*(a[selected]+b[selected])
        avg[:,3:6]=unit(avg[:,3:6])
        prior=pattern(k,p[:,0]*1000,p[:,2]*1000,lod)
        gap=p[:,12:]-prior
        dye=pattern(k,avg[:,0]*1000,avg[:,2]*1000,lod)
        avg[:,12:]=dye+gap[pairs].mean(1)
        index=np.full(len(edges),-1)
        index[selected]=np.arange(len(avg))+len(p)
        chosen=index[include].reshape((-1,3))
        p=np.vstack((p,avg))
        mask=(chosen>=0)@np.array([1,2,4])
        groups=[faces[mask==0]]
        for turn,one,two in ((0,1,3),(1,2,6),(2,4,5)):
            for mode in (one,two):
                keep=mask==mode
                if not np.any(keep):continue
                a,b,c=np.roll(faces[keep],-turn,axis=1).T
                ab,bc,_=np.roll(chosen[keep],-turn,axis=1).T
                groups.append(combine(a,ab,c))
                if mode==one:groups.append(combine(ab,b,c))
                else:groups.extend((combine(ab,b,bc),combine(ab,bc,c)))
        if np.any(mask==7):
            a,b,c=faces[mask==7].T
            ab,bc,ca=chosen[mask==7].T
            groups.extend((combine(a,ab,ca),combine(ab,b,bc),combine(ca,bc,c),combine(ab,bc,ca)))
        faces=np.vstack(groups)
    m.v[idx]=p
    m.t[idx]=faces+base
    change=len(p)-size
    for i in range(idx+1,len(m.t)):m.t[i]+=change
    m.count+=change


def flank(m,k,xgrid,tgrid,pgrid,u,v,side):
    """Project a scale or the gill lip straight onto the tessellated flank.
    Barycentric evaluation keeps surface decorations within a fraction of a
    millimetre of the hide at steep angles near the shoulder."""
    half,top,bot=dimensions(k,u)
    q=np.arcsin(np.clip((v*2.-top-bot)/(top-bot),-.98,.98))
    angle=(q if side==1 else pi-q)%(2*pi)
    qx=xgrid[:,0]
    qa=np.r_[tgrid[0],2*pi]
    i=np.clip(np.searchsorted(qx,u)-1,0,len(qx)-2)
    j=np.searchsorted(qa,angle,side='right')-1
    a=((u-qx[i])/(qx[i+1]-qx[i]))[...,None]
    b=((angle-qa[j])/(qa[j+1]-qa[j]))[...,None]
    c=np.maximum(0.,1.-a-b)
    d=np.maximum(0.,a+b-1.)
    sample=(c*pgrid[i,j]+d*pgrid[i+1,j+1]+(b-d)*pgrid[i,j+1]+(a-d)*pgrid[i+1,j])
    return sample[:,:,:3],unit(sample[:,:,3:6])


def gills(m,k,xgrid,tgrid,pgrid):
    """Curved opening of the operculum and the fine light edge of its lip."""
    ex,_,r=EYES[k]
    t=np.linspace(0.,1.,28)[:,None]
    s=np.array([-.31,.13,.34,.69,1.])[None,:]
    z=r*(-2.84+5.38*t-.71*t*t)
    x=ex-2.46*r-.94*r*gauss((z+.55*r)/(1.87*r))+.283*r*(1.-t)**4
    p=np.sin(.096+t*2.99)**.54
    u=x+p*r*s*.344
    v=z+np.zeros_like(u)
    pigment=pattern(k,u,v,0)
    # Sharp leading shadow, then an iridescent rim.
    pigment=tint(pigment,[23.,26.,28.],p*np.array([0.,.68,.7,.04,0.]))
    pigment=tint(pigment,[211.,210.,171.],p*np.array([0.,0.,0.,.293,0.]))
    for side in (-1,1):
        a,b=flank(m,k,xgrid,tgrid,pgrid,u,v,side)
        pos=a+b*np.array([.00009,.000126,.000148,.000207,.00008])[None,:,None]
        h,w=t.size,s.size
        i=np.arange(h-1)[:,None]*w+np.arange(w-1)[None,:]
        tri=np.stack((i,i+w,i+1,i+1,i+w,i+w+1),axis=2).reshape((-1,3))
        if side<0:tri=tri[:,::-1]
        m.add(pos.reshape((-1,3))*1000.,tri,SCALES,b.reshape((-1,3)),np.stack((u,v),axis=2).reshape((-1,2)))
        m.v[-1][:,12:]=pigment.reshape((-1,3))


def scale_glints(m,k,xgrid,tgrid,pgrid):
    """Small scales turn toward the flank instead of appearing as dots.
    Use barycentric coordinates on the underlying body for each highlight."""
    rng=np.random.default_rng(5013+k)
    interval=(5.4,5.21,3.54,6.43)[k]
    x0=HINGE[k][0]+17.
    end=(38.,47.,31.,62.)[k]
    floats=[]
    for row in range(-19,20):
        x=np.arange(x0,end,interval)+(row%2)*interval*.5
        z=row*interval*.788+2.2*np.sin(x*.022)+.06*x
        z+=rng.uniform(-.041,.041,size=len(x))*interval
        keep=rng.random(len(x))>.25
        floats.append(np.column_stack((x,z,keep)))
    points=np.vstack(floats)
    x,z=points[:,0],points[:,1]
    width,top,bot=dimensions(k,x)
    depth=(2.*z-top-bot)/(top-bot)
    keep=(abs(depth)<.724)&(points[:,2]>0.)
    x=x[keep,None]
    z=z[keep,None]
    size=interval*rng.uniform(.73,1.04,size=(len(x),1))
    u=x+size*np.array([-.31,.036,.34,.004])
    v=z+size*np.array([-.058,.14,.037,-.117])
    rays=rng.uniform(-.17,.82,size=(len(x),1,1))
    hue=pattern(k,u,v,0)
    color=hue+rays*np.array([24.,35.,43.])
    color[:,0,:]*=.91
    color[:,1,:]*=1.061
    color[:,2,:]*=1.017
    color[:,3,:]*=.95
    for side in (-1,1):
        pos,n=flank(m,k,xgrid,tgrid,pgrid,u,v,side)
        pos+=n*.000114
        faces=(4*np.arange(len(x))[:,None,None]+np.array([[[0,1,2],[0,2,3]]])).reshape((-1,3))
        if side<0:faces=faces[:,::-1]
        m.add(pos.reshape((-1,3))*1000.,faces,SCALES,n.reshape((-1,3)),np.stack((u,v),axis=2).reshape((-1,2)))
        m.v[-1][:,12:]=color.reshape((-1,3))
        m.v[-1][:,8]=np.repeat(rng.uniform(.177,.37,size=len(x)),4)


def body(m,k,lod):
    x=stations(BODY[k],[55,31,20,12][lod])
    if k==2 and lod<=2:
        cuts=np.r_[[17.,1.,-12.,-25.,-37.,-48.]]
        if lod<2:cuts=np.r_[cuts,cuts+4.,cuts-4.]
        x=np.unique(np.r_[x,cuts])
        x=x[np.r_[True,np.diff(x)>.44]]
    x=x[:,None]
    t=np.linspace(0.,2*pi,[24,14,10,8][lod],endpoint=False)[None,:]
    width,top,bottom=dimensions(k,x)
    z=.5*(top+bottom)+.5*(top-bottom)*np.sin(t)
    y=width*np.cos(t)
    c=pattern(k,x,z,lod)
    # A staggered glint on the overlapping scales, subdued near the face.
    size=[5.7,5.36,3.45,6.08][k]
    layer=np.sin(2.49*x/size+2.01*np.cos(z*1.25/size))*np.sin(z*1.91/size)
    shimmer=grain(x*.219,y*.281,z*.284,71+k)
    flank=ease(.1,.73,np.abs(np.cos(t)))
    c*=1.+(.049*shimmer+.041*layer*flank)[...,None]
    # A shallow cheek recess and shadow at the gill cover.
    ex,ez,r=EYES[k]
    gill=gauss((x-ex+2.61*r+.79*r*gauss((z+.62*r)/(r*1.78)))/3.2)
    gill*=gauss((z+.5*r)/(2.55*r))
    orbit=gauss((x-ex)/(1.46*r))*gauss((z-ez)/(1.31*r))
    c*=1.-(.34*gill+.25*orbit)[...,None]
    y*=1.-gill*.027
    c*=1.-(.13*gauss((x-HINGE[k][0])/10.))[...,None]
    metal=[.122,.16,.09,.282][k]
    mat=Surface('d1d7de',.32,metal,tex=0,scale=7.65)
    rough=np.clip(.326-.067*layer*flank+.037*shimmer,.218,.441)
    start=len(m.v)
    skin(m,combine(x,y,z)*.001,c,rough,mat)
    if lod<=1:
        data=m.v[start].reshape(len(x),t.size+1,-1)
        if lod==0:
            scale_glints(m,k,x,t,data)
            gills(m,k,x,t,data)
        refine(m,start,k,1 if lod else 2,lod)


def median(m,k,lod,dorsal):
    outline=(DORSAL if dorsal else ANAL)[k]
    d=1. if dorsal else -1.
    x=stations(outline,[47,19,11,7][lod])[:,None]
    top=sample(outline,x)[0]
    _,back,belly=dimensions(k,x)
    base=(back if dorsal else belly)-(4.+2.45*lod)*d
    # Taper the detached posterior portion back into the trailing rim.
    reach=.74*outline[2][0]+.26*outline[1][0]
    f=np.clip((x-x[0])/(reach-x[0]),0,1)
    base=mix(top[0]-d*.5,base,.67*np.sqrt(f)+.33*f)
    top=base+d*np.maximum(1.4,(top-base)*d)
    t=np.linspace(0.,2*pi,[10,8,6,5][lod],endpoint=False)[None,:]
    s=.5+.5*d*np.sin(t)
    z=mix(base,top,s)
    # Match the spacing of rays up the membrane. More distant shapes keep
    # their pale free margins but skip the fine changes in thickness.
    rle=x+.493*z*d+.00193*x*x
    flex=np.sin(.704*rle)*(.66 if lod else 1.)
    y=(3.37 if k!=2 else 2.1)*(1.-s*.865)*np.cos(t)*(1.+.15*flex)
    y*=.177+.823*ease(0.,.388,f)
    y+=s*s*1.12*np.sin(x*.082)*(.16+.84*f)
    c=pattern(k,x,z,lod,True)
    rim=ease(.795,.99,s)
    lining=([231,237,225],[24,27,42],[33,94,189],[217,215,179])[k]
    c=tint(c,lining,rim*.68)
    c*=1.+(.143*np.cos(rle*.33)*s+.114*flex)[...,None]
    skin(m,combine(x,y,z)*.001,c,.37,MEMBRANE)
    if k==0 and dorsal:
        trail=[(13,0,98),(10,.18,127),(-9,1.8,153),(-51,4.3,167),
               (-104,8.1,164),(-148,4.1,144),(-164,2.1,143)]
        m.pipe(trail,[1.38,8.1,6.7,4.5,3.7,2.1,.48],MEMBRANE.hue('edefde'),
               [10,7,5,4][lod],up=(0,1,0),samples=[28,15,10,6][lod],flat=.286)


def caudal(m,k,lod):
    profile=CAUDAL[k]
    z=stations(profile,[32,15,10,7][lod])[:,None]
    rear,front,span=sample(profile,z)
    t=np.linspace(0.,2*pi,[12,8,6,5][lod],endpoint=False)[None,:]
    u=.5+.5*np.cos(t)
    x=mix(rear,front,u)
    a=np.arctan2(z,7.-x)
    ray=np.cos(a*42.)
    y=span*np.sin(t)*(1.+.106*ray)+.93*np.sin(x*.11)*ease(0.,-33.,x)
    if k==0:
        c=tint(BLACK,CHALK,ease(.116,.018,u))
        c=tint(c,[224,180,51],ease(-7.,6.,x))
    elif k==1:
        c=tint([255,202,21],[14,19,29],ease(.446,.615,np.abs(a)))
        c=tint(c,[212,184,76],ease(.096,.012,u)*.34)
    elif k==2:
        c=tint([231,73,25],[255,172,54],ease(-.84,.93,ray))
        c=tint(c,[246,185,111],ease(.312,.03,u))
    else:
        c=tint([238,154,31],[251,211,72],ease(-1.,.98,ray))
        c=tint(c,[255,224,145],ease(.17,.015,u))
    c*=1.+(.108*ray*ease(1.,.22,u))[...,None]
    skin(m,combine(x,y,z)*.001,c,.363,MEMBRANE)


HEIGHT = [(0.,.247),(.33,.56),(.65,.82),(.78,.801),(.95,.39),(1.,.092)]
CURL = [(0.,-.25),(.23,.18),(.64,.46),(.88,.52),(1.,.44)]


def paired(m,k,lod):
    # Side fins fan from the shoulder. The outer rays sweep further back
    # than the lower edge and each tip curls toward the body.
    x,z,length,height=(
        (32,-8,55,18),(44,-3,56,19),(27,-2,31,10),(49,-4,69,13))[k]
    y=breadth(k,x,z)
    fin=([161,166,145],[22,76,151],[211,76,32],[118,126,126])[k]
    tip=([200,193,142],[251,193,32],[249,163,52],[182,166,141])[k]
    u=np.linspace(1.,0.,[17,10,6][lod])[:,None]
    t=np.linspace(0,2*pi,[12,8,6][lod],endpoint=False)[None,:]
    height_scale=sample(HEIGHT,u)[0]
    offset=sample(CURL,u)[0]
    z0=z+height_scale*np.sin(t)*height
    z0+=height*(-.71*np.sin(u*pi*.73)+u*u*(.869 if k!=3 else -.617))
    x0=x+4.-u*length
    y0=y+offset*height+.066*(z0-z)+np.cos(t)*(2.34-1.42*u)
    ray=np.cos(41.*np.arctan2(z0-z,6.+u*length))
    bright=ease(.67,.89,u+.142*np.sin(t))
    shade=(.74+.23*ease(.08,.61,u)+.13*ray+.043*np.cos(17.7*u))
    c=tint(fin,tip,bright)*shade[...,None]
    for side in (-1,1):
        with m.at(scale=(1,side,1)):
            skin(m,combine(x0,y0,z0)*.001,c,.34+.06*ray,MEMBRANE)
            if lod==0:
                for q in (-.71,-.53,-.25,-.04,.18,.4,.615):
                    h=np.linspace(.09,.757+.134*q,10)
                    hh=sample(HEIGHT,h)[0]
                    xx=x+4.-h*length
                    zz=z+height*(hh*q-.71*np.sin(h*pi*.73)+h*h*(.869 if k!=3 else -.617))
                    yy=y+height*sample(CURL,h)[0]
                    yy+=.066*(zz-z)+np.sqrt(1.-q*q)*(2.34-1.42*h)
                    m.pipe(combine(xx,yy,zz),np.linspace(.193,.074,len(h)),Surface(fin,.31,.162,tex=5).tint(1.286),4)
            if lod<2:
                pz=dimensions(k,x-5)[2]
                mat=MEMBRANE.hue(['454642','195093','e6501f','c87d6f'][k])
                m.pipe([(x+3,4,pz+13),(x-7,7,pz+4),(x-.51*length,9,pz-9),
                        (x-.75*length,13,pz-14)],np.array([.32,.42,.31,.045])*height,
                       mat,7 if lod==0 else 5,up=(0,1,0),flat=.201,samples=9 if lod==0 else 5)


def features(m,k,lod):
    ex,ez,r=EYES[k]
    ey=breadth(k,ex,ez)
    bronze=Surface(['ae9e73','624d3c','ad5e24','aa6750'][k],.242,.224,tex=5)
    eye=EYE.hue('0a1014')
    mouth=EYE.hue(['191e1f','21364a','612e23','4b4746'][k])
    dx=.5*(breadth(k,ex-1.,ez)-breadth(k,ex+1.,ez))
    dz=.5*(breadth(k,ex,ez-1.)-breadth(k,ex,ez+1.))
    if lod<2:
        # The mouth closes around a soft horizontal seam.
        lip,span,top,bot=BODY[k][-1]
        z=(top+bot)*.5
        col=pattern(k,lip,z,lod)
        lipmat=Surface(tuple(col*.86),.329,.072,tex=5)
        height=top-bot
        m.ball((lip+.318,0.,z),(.749,span*1.034,height*.18),mouth,9,4)
        for side in (-1,1):
            m.ball((lip-.054,0.,z+side*height*.301),
                   (1.18,span*1.072,height*.27),lipmat.tint(.86 if side<0 else 1.064),
                   11 if lod==0 else 7,5 if lod==0 else 4)
    for s in (-1,1):
        with m.at((ex,s*(ey-.086*r),ez),basis((dx,s,dz)),scale=np.full(3,r)):
            if lod==0:
                # The cornea sits inside a shaded, slightly oval eye socket.
                q=np.linspace(0.,2*pi,18,endpoint=False)[None,:]
                rim=np.array([1.37,1.15,.975,.902,.859,.785,.614])[:,None]
                depth=np.array([-.29,.028,.115,.129,.15,.166,.197])[:,None]
                lift=.04*np.cos(2.*q+.47)+.035*np.sin(q)
                x=depth+lift*(rim-.82)*2.
                green=pattern(k,ex,ez,lod)
                gold=np.array([(166,145,86),(104,85,63),(143,78,33),(162,107,79)][k])
                pigments=np.vstack((green,green*.79,green*.56,green*.41,gold*.53,gold,gold*.83))[:,None,:]
                filaments=.866+.19*np.sin(q*7.+.52)+.13*np.cos(q*3.-.96)-.17*np.sin(q)
                iris=pigments*filaments[...,None]
                skin(m,combine(x,rim*np.cos(q),rim*np.sin(q)*(.91+.034*np.cos(q)))*.001,
                     iris,.255,bronze,False)
            elif lod==1:
                m.lathe([(-.09,.964),(.157,.841),(.216,.672)],bronze,9)
            m.ball((.134,.074*s,.016),(.154,.713,.611),eye,[16,10,7][lod],[7,4,4][lod])
            if lod<2:
                m.ball((.268,-.117*s,.234),(.018,.126,.046),GLINT,7,4)
                m.ball((.258,.128*s,.313),(.011,.036,.035),GLINT,5,3)
        if lod<2:
            x,_,up,low=BODY[k][-1]
            z=(up+low)*.5
            size=[10.,11.,8.,17.][k]
            t=np.linspace(0.,1.,9)
            f=x-size*t
            a=z+.41*np.sin(t*5.)-.46*t
            p=combine(f,breadth(k,f,a)*s,a)
            m.pipe(p,np.linspace(.733,.189,len(p)),mouth,6)


def fish(m,k,lod):
    body(m,k,lod)
    if lod<3 or k==0:
        median(m,k,lod,True)
        median(m,k,lod,False)
    if lod<3:
        paired(m,k,lod)
        features(m,k,lod)
    else:
        x,z=HINGE[k]
        with m.at((x,0.,z)):
            caudal(m,k,lod)


def build(stage=False,samples=42):
    for k in range(4):
        for lod in range(3):
            m=Mesh(lod)
            fish(m,k,lod)
            save(m,f'fish{k}',lod,min(samples,[32,19,11][lod]),.025,.336,stage)
            m=Mesh(lod)
            caudal(m,k,lod)
            save(m,f'fish{k}_tail',lod,min(samples,16),.017,.29,stage)
        m=Mesh(3)
        fish(m,k,3)
        save(m,f'shoal{k}',0,min(samples,9),.022,.32,stage)
