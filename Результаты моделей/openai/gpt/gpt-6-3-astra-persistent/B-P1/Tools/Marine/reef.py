"""Small original reef colonies and holdfasts in metres.

Build each silhouette completely from a seed before choosing tessellation.
This keeps tips, principal branches and coral plates in the same locations
through the four detail levels. Roots extend into the seafloor.
"""
from functools import lru_cache

from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import Voronoi
from surface import *


SHELL = Surface('946243',.668,.017,tex=1,scale=2.4)
CORAL = Surface('986258',.617,.019,tex=1,scale=4.3)
VELVET = Surface('925666',.724,.011,tex=0,scale=4.2)
KELP = Surface('658344',.453,.018,tex=0,scale=3.1)
Z = np.array([0.,0.,1.])
GOLDEN = pi*(3.-np.sqrt(5.))


def radial(angle):
    return combine(np.cos(angle),np.sin(angle),0.)


def turn(sides):
    return np.linspace(0.,2*pi,sides,endpoint=False)[None,:]


def frames(path,guide=None):
    """Transport a transverse vector along a growing stem."""
    forward=unit(np.gradient(path,axis=0))
    if guide is None:guide=basis(forward[0])[:,2]
    base=[]
    for f in forward:
        axis=unit(np.cross(guide,f))
        guide=np.cross(f,axis)
        base.append((axis,guide))
    return np.swapaxes(np.array(base),0,1)


def stem(path,radius,q,guide=None):
    a,b=frames(path,guide)
    c=np.cos(q)[...,None]*a[:,None,:]+np.sin(q)[...,None]*b[:,None,:]
    return np.asarray(path)[:,None,:]+np.asarray(radius)[...,None]*c


def corallites(m,p,color,seed,count,radius,top=.0,light=.26):
    """Sample triangle areas to grow small coloured polyps on the skin.
    One batch holds the whole field. Each pore has five outward-facing
    facets and a dark centre with a narrow, warm lip."""
    if count<=0:return
    rng=np.random.default_rng(seed)
    q=np.roll(p,-1,axis=1)
    u=p[1:]-p[:-1]
    v=q[:-1]-p[:-1]
    normal=np.cross(v,u)
    weight=np.linalg.norm(normal,axis=-1)*(unit(normal)[...,2]>top)
    uv=weight.ravel()
    if uv.sum()<1.e-7:return
    sample=rng.choice(len(uv),size=count,p=uv/uv.sum())
    i,j=np.unravel_index(sample,weight.shape)
    face=unit(normal[i,j])
    base=unit(u[i,j])
    side=np.cross(face,base)
    t=rng.uniform(0.,1.,size=(count,1))
    s=rng.uniform(0.,1.,size=(count,1))
    r=radius*rng.uniform(.57,1.26,size=(count,1,1))
    x=(1.-t)*s
    a=p[i,j]+t*u[i,j]+x*v[i,j]
    colors=color[i,j]
    colors=colors+(color[i+1,j]-colors)*t+(color[i,(j+1)%p.shape[1]]-colors)*x
    q=turn(5)+rng.uniform(-1.,1.,(count,1))
    e=np.cos(q)[...,None]*base[:,None,:]+np.sin(q)[...,None]*side[:,None,:]
    upper=face[:,None,:]
    rim=a[:,None,:]+r*(e+.196*upper)
    peak=a[:,None,:]+r*upper*rng.uniform(.38,.82,size=(count,1,1))
    ring=unit(upper+.447*e)
    xyz=np.concatenate((rim,peak),axis=1).reshape((-1,3))
    n=np.concatenate((ring,upper),axis=1).reshape((-1,3))
    i=6*np.arange(count)[:,None]+np.arange(5)[None,:]
    faces=combine(i,np.roll(i,-1,axis=1),i-i%6+5).reshape((-1,3))
    bright=tint(colors,[249,197,125],light*rng.uniform(.51,1.3,size=count))
    dark=colors*rng.uniform(.26,.64,size=(count,1))
    shade=np.concatenate((np.repeat(bright[:,None,:],5,axis=1),dark[:,None,:]),axis=1)
    m.add(xyz*1000.,faces,VELVET,n,xyz[:,:2]*1000.)
    m.v[-1][:,12:]=shade.reshape((-1,3))


def boulder(m,center,radii,seed,lod,main):
    """Pitted limestone rich in dark red coralline algae on the lit face."""
    if main:
        n,h=[39,17,11,7][lod],[17,7,5,4][lod]
    else:
        n,h=[11,8,6,5][lod],[7,5,4,3][lod]
    q=turn(n)
    t=np.linspace(-1.39,1.494,h)[:,None]
    x,y,z=combine(np.cos(q)*np.cos(t),np.sin(q)*np.cos(t),np.sin(t)).transpose(2,0,1)
    w=grain(2.84*x,2.77*y,2.17*z,seed)
    noise=grain(6.14*x,7.44*y,6.65*z,seed+7)
    fleck=grain(14.8*x,17.1*y,13.4*z,seed+13)
    r=1.+.129*w+.046*noise+.021*fleck
    z=.94*z+.065*x-.08*y
    p=center+combine(x*r,y*r,z*(.95+.1*r)+.073*w+.019*noise)*radii
    mat=grain(1.38*x,2.16*y,2.41*z,seed+19)
    brown=tint([39,38,34],[154,135,105],ease(-.69,.89,z+.37*w))
    film=tint([67,84,66],[118,83,79],ease(-.92,1.,mat-.27*noise))
    color=tint(brown,film,ease(.053,.62,z+.71*noise+.417*fleck))
    color+=(18.*w+28.*noise+32.*fleck)[...,None]
    skin(m,p,color,.748+.069*noise,SHELL)
    if main and lod==0:corallites(m,p,color,seed+171,161,.0128,.136,.232)


def foot(m,seed,lod,scale):
    rng=np.random.default_rng(seed)
    rx,ry,h=scale
    boulder(m,np.array([0.,0.,-.021]),np.array([rx,ry,h]),seed,lod,True)
    for i in range([6,4,2,0][lod]):
        a=i*GOLDEN+.034*seed
        size=rng.uniform(.151,.321)
        p=radial(a)*np.array([rx,ry,0.])*rng.uniform(.709,.856)-Z*.034
        radii=np.array([rx,ry,h*2.08])*size
        boulder(m,p,radii,seed+3*i+639,lod,False)


def sponge(m,origin,scale,tilt,seed,lod,hue):
    """Scalloped tube colony with recessed openings and a raised collar."""
    rng=np.random.default_rng(seed)
    x,y,z=origin
    for i in range([7,6,4,2][lod]):
        a=i*GOLDEN+.124*seed
        off=radial(a)*np.sqrt(i)*.089
        lean=tilt*.31+off*rng.uniform(1.26,1.79)
        length=(.56-.036*i)*rng.uniform(.86,1.23)
        radius=rng.uniform(.051,.078)
        phase=rng.random()*2.*pi
        shade=rng.uniform(.81,1.16)
        with m.at(np.array([x,y,z])*1000.,scale=np.full(3,scale)):
            profile=np.array([
                [-.13,.77],[.03,.96],[.34,1.08],[.61,.91],[.78,1.12],
                [.93,1.05],[1.0,1.01],[1.014,.811],[.961,.697],
                [.82,.68],[.61,.519],[.42,.27]])
            subset=(list(range(12)),[0,2,4,6,7,9,11],[0,2,6,7,11],[0,6,7,11])[lod]
            c,r=profile[subset].T
            c,r=c[:,None],r[:,None]
            q=turn([13,9,6,5][lod])
            wave=.081*np.sin(3.*q+phase)+.054*np.cos(5.*q-.64*phase)
            z0=c*length+.014*wave/.15*ease(.24,1.,c)
            delta=np.sin(1.21*phase+q*2.14+3.46*c)
            width=radius*r*(1.+wave+.078*delta)
            path=off*.88+z0[...,None]*(lean+Z)+(.023*np.sin(5.21*c+phase)*c)[...,None]*radial(a-.55)
            p=path+radial(q)*width[...,None]
            lint=grain(p[...,0]*43.,p[...,1]*36.,p[...,2]*57.,seed+i)
            rim=ease(.923,1.023,c)
            pigment=tint(hue,[231,156,132],rim*.61)
            inside=ease(.97,.64,r)*ease(.943,.51,c)
            pigment*=1.-.85*inside[...,None]
            pigment=pigment*shade*(.79+.14*delta+.29*lint+.22*c)[...,None]
            skin(m,p,pigment,.64,VELVET)
            if lod==0:corallites(m,p[:6],pigment[:6],seed+i*7,19,.012,-.74,.22)


def branch_curve(start,heading,length,turning,wiggle,phase,u):
    """A growing branch turns up as it approaches light."""
    u=np.asarray(u)[...,None]
    drift=np.sin(phase+u*5.33)-sin(phase)
    return start+length*(heading*u+turning*u*u+wiggle*drift)


def antlers(seed):
    """Recursive skeleton. Every child grows from the actual parent path."""
    rng=np.random.default_rng(seed)
    rods=[]
    def grow(start,angle,tilt,length,width,depth,theme,index):
        facing=radial(angle)
        left=radial(angle+pi*.5)
        heading=cos(tilt)*facing+Z*sin(tilt)
        phase=rng.uniform(0.,2.*pi)
        turning=(Z*.299-facing*.132)*cos(tilt)+left*rng.uniform(-.135,.135)
        wiggle=left*rng.uniform(.009,.021)+facing*.016
        curve=start,heading,length,turning,wiggle,phase
        rods.append((curve,width,depth,theme,index))
        children=(rng.integers(4,7) if depth==0 else rng.integers(1,4) if depth==1 else 0)
        first=rng.choice((-1,1))
        for j in range(children):
            u=.254+.692*((j+rng.uniform(.035,.87))/children)
            azimuth=angle+first*((-1.)**j)*rng.uniform(.68,1.68)
            rad=width*(1.-.403*u)*rng.uniform(.62,.95)
            shin=rng.uniform(.264,.607)*length*(1.-.27*u)
            theta=rng.uniform(.37,1.37) if depth==0 else rng.uniform(.26,1.42)
            at=branch_curve(*curve,u)
            grow(at,azimuth,theta,shin,rad,depth+1,theme,j)
    for i in range(15):
        angle=i*GOLDEN-.58
        v=radial(angle)
        start=v*rng.uniform(.01,.103)+Z*.126
        length=rng.uniform(.586,.807)
        if i<3:theta=rng.uniform(.72,1.201)
        else:theta=rng.uniform(.096,.591)
        grow(start,angle,theta,length,rng.uniform(.029,.044),0,0,i)
    for i in range(5):
        angle=i*GOLDEN+.38
        start=np.array([.312,-.197,.05])+radial(angle)*.047
        grow(start,angle,rng.uniform(.34,1.12),rng.uniform(.219,.314),
             rng.uniform(.018,.029),0,1,14+i)
    return rods


def staghorn(m,lod):
    foot(m,190,lod,(.453,.387,.18))
    for k,(curve,width,depth,theme,index) in enumerate(antlers(10771)):
        if lod==1 and depth==2 and k%6:continue
        if lod==2 and (depth==2 or depth==1 and index%3 and branch_curve(*curve,1.)[2]<.911):continue
        if lod==3 and (theme or depth==2 or depth==1 and branch_curve(*curve,1.)[2]<1.05):continue
        n=([8,6,4,3],[5,4,3,3],[4,3,3,3])[depth][lod]
        h=([9,6,4,3],[6,4,3,2],[4,3,2,2])[depth][lod]
        if lod==0:u=np.r_[np.linspace(0.,.877,h-2),.964,1.]
        else:u=np.linspace(0.,1.,h)
        path=branch_curve(*curve,u)
        q=turn(n)
        u=u[:,None]
        shape=1.-u*.388
        shape*=1.-ease(.929,1.,u)*(.526 if lod==0 else .22 if lod==1 else .09)
        bark=np.cos(3.0*q+u*3.1+k*.78)
        r=width*shape*(1.+.122*lod+.124*bark+.059*np.sin(u*19.+q*2.))
        p=stem(path,r,q)
        h=grain(32.*p[...,0],21.*p[...,1],28.*p[...,2],3)
        tone=(.81+.203*h+.16*bark+.244*u)
        if theme==0:
            dark,light,ivory=[99,55,36],[192,127,59],[241,211,154]
        else:
            dark,light,ivory=[70,53,81],[147,79,159],[210,191,242]
        base=tint(dark,light,ease(.024,.571,p[...,2]+.16*depth))
        crown=ease(.746,.986,u+.065*h)
        color=tint(base,ivory,crown*.894)*tone[...,None]
        skin(m,p,color,.612+.042*h,CORAL)
        if lod==0 and depth<2:
            corallites(m,p[:-2],color[:-2],8164+k,(24,3)[depth],width*.231,-.36,.39)


def plate(m,center,radius,tilt,seed,lod,small=False):
    """A plate unfurls gently into the light with a fine, scalloped lip."""
    n=([42,19,10,7] if small else [68,33,14,8])[lod]
    q=turn(n)
    outline=np.array([
        [.059,-.127],[.29,-.093],[.598,-.056],[.81,-.038],[.938,-.031],
        [.989,-.013],[1.,.005],[.981,.015],[.921,.015],[.841,.018],
        [.716,.013],[.622,.021],[.484,.012],[.306,-.002],[.057,-.028]])
    keep=([0,2,3,4,5,6,7,8,9,10,11,12,13,14],[0,2,4,6,8,9,12,14],
          [0,3,6,8,14],[0,6,14])[lod]
    ids=np.array(keep)
    r,d=outline[ids].T
    r,d=r[:,None],d[:,None]
    lip=ease(.935,.995,r)
    base=ease(4.,8.,ids[:,None])
    a=seed*.113
    broad=.121*np.sin(q*3.+a)+.126*np.sin(q*5.-3.24*a)+.043*np.cos(q*8.+.712*a)
    fine=.042*np.sin(q*11.+a)+.036*np.cos(q*15.+a*2.12)+.021*np.sin(q*22.+a)
    radial_fold=r*(1.+broad+fine*.875)
    wave=np.sin(q*8.+a*1.77)+.226*np.cos(3.*q-.22*a)+.57*np.sin(13.*q+a)
    z=.148*r*r+.043*wave*r*r+.059*np.cos(q*3.+a)*r+d
    z+=.018*np.sin(19.*q+a)*r**3
    p=combine(radial_fold*np.cos(q),radial_fold*np.sin(q),z)
    h=grain(p[...,0]*8.41,p[...,1]*8.65,z*9.3,seed)
    noise=grain(p[...,0]*28.5,p[...,1]*29.74,z*13.,seed+79)
    brown=tint([70,35,28],[123,55,43],ease(.13,.96,r))
    if small:
        red=tint([111,54,32],[215,113,43],ease(.07,.87,r+.146*h))
    else:
        red=tint([118,43,35],[201,64,41],ease(.07,.87,r+.146*h))
    red=tint(red,[156,41,34],.41*ease(-.61,.72,h))
    color=tint(brown,red,base)
    rim=tint([231,143,72],[242,196,139],ease(-.73,.63,h+.48*noise))
    color=tint(color,rim,lip*.818)
    bands=.146*np.sin(r*32.+h*1.58)*base
    color*=1.+(.146*h+.184*noise+bands)[...,None]
    with m.at(np.array(center)*1000.,tilt):
        skin(m,p*radius,color,.682-.06*noise,CORAL)
        if lod==0:
            corallites(m,p*radius,color,seed+231,round(radius*radius*612.),.0068,.55,.31)


def shelves(m,lod):
    foot(m,406,lod,(.445,.322,.175))
    plates=[
        ((-.126,.039,.123),.529,(-4.,2.,-17.)),((-.155,.04,.24),.517,(2.,5.,73.)),
        ((-.151,.064,.354),.459,(3.,4.,11.)),((-.16,.062,.469),.359,(4.,7.,16.)),
        ((-.175,.095,.559),.248,(8.,12.,16.)),
        ((.299,.054,.096),.316,(-3.,8.,73.)),((.337,.039,.184),.314,(-3.,5.,18.)),
        ((.337,.043,.259),.254,(2.,-2.,66.)),((.34,.034,.327),.164,(5.,-6.,27.))]
    # A supporting column hidden between the plates.
    line(m,[(-.125,.023,.093),(-.162,.059,.285),(-.167,.088,.539)],
         [.129,.086,.037],SHELL.hue('753825'),[13,10,7,5][lod])
    line(m,[(.243,.041,.045),(.313,.04,.184),(.338,.042,.311)],
         [.088,.067,.034],SHELL.hue('753825'),[11,8,6,4][lod])
    keep=(range(9),range(9),[0,1,2,3,4,5,6,7],[0,2,4,5,7])[lod]
    for k in keep:
        center,radius,tilt=plates[k]
        plate(m,center,radius,tilt,905+27*k,lod,k>=5)
    sponge(m,[.128,-.389,.023],.673,np.array([.21,-.81,0.]),211,lod,[103,53,121])


def vessel(m,edges,pigments,thickness):
    """Tapered, closed prisms fuse the nodes of a sea fan. Smooth normals
    keep the tubes round enough for their tiny projected widths."""
    a,b=np.swapaxes(np.array(edges),0,1)
    color=np.array(pigments)
    width=np.array(thickness)[:,None,None]
    forward=unit(b-a)
    left=unit(np.cross(forward,[0.,1.,0.]))
    up=np.cross(forward,left)
    q=turn(3)
    radial=left[:,None,:]*np.cos(q)[...,None]+up[:,None,:]*np.sin(q)[...,None]
    t=forward[:,None,:]
    x=a[:,None,:]
    y=b[:,None,:]
    xyz=np.concatenate((x+width*radial,y+.798*width*radial,x-1.11*width*t,y+width*t),axis=1)
    normals=np.concatenate((unit(radial-.18*t),unit(radial+.23*t),-t,t),axis=1)
    tri=[]
    for i in range(3):
        j=(i+1)%3
        tri.extend(((i,j,i+3),(j,j+3,i+3),(j,i,6),(i+3,j+3,7)))
    faces=(np.arange(len(a))[:,None,None]*8+np.array(tri)).reshape((-1,3))
    uv=xyz[:,:,[0,2]].reshape((-1,2))
    m.add(xyz.reshape((-1,3))*1000.,faces,VELVET,normals.reshape((-1,3)),uv*1000.)
    shade=np.array([.88,1.05,.95,1.04,1.15,1.11,.86,1.27])
    m.v[-1][:,12:]=(color[:,None,:]*shade[None,:,None]).reshape((-1,3))


def fan_depth(x,z):
    return .081*x+.081*(z-.1)*np.sin(x*5.31+.4*z)+.039*(z-.1)*np.sin(13.26*x+.87*z)


def fan_shape(u,v):
    """Warp a broad web into a relief of folded channels and scallops."""
    length=1.+.046*np.sin(6.14*u)+.054*np.cos(11.13*u)+.027*np.sin(21.22*u)
    length-=.085*gauss((u-.35)/.087)+.066*gauss((u+.58)/.127)
    size=length*v
    theta=(u+.021*np.sin(u*3.12+v*4.86)-.05)*1.25
    x=.862*size*np.sin(theta)-.054*v*v
    z=.161+size*(.14+.911*np.cos(theta))
    return combine(x,fan_depth(x,z),z)


def web(m,lod,small):
    """Build irregular openings between interconnected fan branches.

    A row of external sites encloses the colony. Adjacent cells share
    crests, each with a rounded profile that tapers toward the opening.
    The same folded surface supports thicker, darker radial veins.
    """
    if lod==3 and small:return
    rng=np.random.default_rng(945+int(small))
    root=np.array([64,33,63] if small else [102,44,31])
    outer=np.array([156,61,131] if small else [205,53,24])
    top=np.array([222,145,151] if small else [248,116,43])
    def dye(v):
        return tint(tint(root,outer,ease(.04,.67,v)),top,ease(.879,1.041,v))

    step=([.098,.213,.398] if small else [.0485,.109,.203,.309])[lod]
    x,z=np.meshgrid(np.arange(-1.63,1.64,step),np.arange(-.66,2.14,step))
    x=x.ravel()+step*rng.uniform(-.476,.476,size=x.size)
    z=z.ravel()+step*rng.uniform(-.469,.469,size=z.size)
    x+=.062*np.sin(4.87*z+x*6.16)+.037*np.cos(z*11.-x*5.1)
    z+=.053*np.cos(5.28*x-6.64*z)
    u=np.arctan2(x/.862,(z-.161)/1.051)/1.25+.05
    v=np.hypot(x/.862,(z-.161)/1.051)
    length=1.+.046*np.sin(6.14*u)+.054*np.cos(11.13*u)+.027*np.sin(21.22*u)
    length-=.085*gauss((u-.35)/.087)+.066*gauss((u+.58)/.127)
    active=(v<length)&(v>.086)&(np.abs(u)<.998)
    # A few natural openings break the continuity of the network.
    if lod==0:
        active&=~(((u+.347)/.071)**2+((v-.681)/.077)**2<1.)
        active&=~(((u-.584)/.061)**2+((v-.811)/.111)**2<1.)
    sites=np.column_stack((x,z))
    diagram=Voronoi(sites)
    corners=diagram.vertices
    cells=[]
    owner=[]
    next_index=[]
    for site in np.flatnonzero(active):
        ids=np.asarray(diagram.regions[diagram.point_region[site]])
        if np.any(ids<0):continue
        poly=corners[ids]
        signed=np.sum(poly[:,0]*np.roll(poly[:,1],-1)-poly[:,1]*np.roll(poly[:,0],-1))
        if signed<0:ids=ids[::-1]
        idx=len(cells)
        cells.extend(ids)
        owner.extend([site]*len(ids))
        next_index.extend(np.roll(np.arange(len(ids))+idx,-1))
    cells=np.array(cells)
    owner=np.array(owner)
    j=np.array(next_index)
    i=np.arange(len(cells))
    n=len(i)
    p=corners[cells]
    # Pull each aperture toward its cell centroid. This keeps the wall
    # thickness substantial between sites that happen to land close by.
    centroid=np.zeros_like(sites)
    np.add.at(centroid,owner,p)
    centroid/=np.maximum(1,np.bincount(owner,minlength=len(sites)))[:,None]
    centers=mix(sites[owner],centroid[owner],.731)
    aperture=rng.uniform(.56,.882,len(x))+.045*ease(.086,.95,v)
    opening=centers+(p-centers)*aperture[owner,None]
    x,z=p.T
    size=np.hypot(x/.862,(z-.161)/1.051)
    width=step*(.107-.041*size)
    pigment=dye(size)
    pigment*=1.+(.241*grain(x*17.,z*23.,15.*x+z,49))[...,None]
    xyz=combine(x,fan_depth(x,z),z)
    opens=combine(opening[:,0],fan_depth(*opening.T),opening[:,1])
    offset=combine(0.,width,0.)
    uv=np.vstack((p,opening))*1000.
    colors=np.vstack((pigment,pigment*rng.uniform(.639,.926,size=(n,1))))
    faces=np.stack((i,j,i+n,j,j+n,i+n),axis=1).reshape((-1,3))
    # Analytic tangent approximation lets the folded net catch grazing light.
    dx=(fan_depth(x+.001,z)-fan_depth(x-.001,z))*500.
    dz=(fan_depth(x,z+.001)-fan_depth(x,z-.001))*500.
    normal=unit(combine(.53*dx,-1.,.53*dz))
    inward=combine(centers[:,0]-x,fan_depth(*centers.T)-fan_depth(x,z),centers[:,1]-z)
    for sign in (-1,1):
        p3=np.vstack((xyz-sign*offset,opens))
        normals=np.vstack((sign*normal,unit(sign*normal+.826*unit(inward))))
        f=faces if sign==1 else faces[:,::-1]
        # Draw the shading direction into a very steep facet near a fold.
        # This matters where two distant corners surround a narrow pore.
        a,b,c=p3[f].transpose(1,0,2)
        fn=unit(np.cross(b-a,c-a))
        for _ in range(3):
            narrow=np.sum(fn*normals[f].mean(axis=1),axis=1)<.063
            if not np.any(narrow):break
            np.add.at(normals,f[narrow],fn[narrow,None,:]*.47)
            normals=unit(normals)
        m.add(p3*1000.,f,VELVET,normals,uv)
        m.v[-1][:,12:]=colors
    # Close only exposed boundaries. Neighbouring cells share their crest.
    keys=np.stack((cells,cells[j]),axis=1)
    _,ix,count=np.unique(np.sort(keys,axis=1),axis=0,return_inverse=True,return_counts=True)
    mask=count[ix].ravel()==1
    a,b=i[mask],j[mask]
    walls=np.stack((a,a+n,b,a+n,b+n,b),axis=1).reshape((-1,3))
    m.add(np.vstack((xyz-offset,xyz+offset))*1000.,walls,VELVET,uv=np.vstack((p,p))*1000.)
    m.v[-1][:,12:]=pigment[walls.ravel()%n]*.872

    if lod<2:
        tips=a[(size[a]>.873)&(rng.random(len(a))>.417)]
        travel=unit(xyz[tips]-np.array([.032,0.,.155]))
        travel+=rng.uniform(-.26,.26,size=travel.shape)
        tips3=xyz[tips]+travel*step*rng.uniform(.326,.972,size=(len(tips),1))
        vessel(m,np.stack((xyz[tips],tips3),axis=1),pigment[tips],width[tips]*1.17)
    # Stronger central rays. They follow the same folded surface as the web.
    line(m,[(0.,0.,.026),(.008,.002,.083),(-.003,0.,.164),(-.003,.009,.239)],
         [.069,.052,.045,.032],CORAL.hue(root),[10,7,5,4][lod])
    if lod==3:return
    n=[6,5,4][lod]
    q=turn(n)
    for i,angle in enumerate([-.91,-.64,-.39,-.138,.134,.391,.61,.914]):
        if lod==2 and i%2:continue
        y=np.linspace(.0,.736+.157*sin(i*1.873),[15,8,4][lod])
        u=angle-.147*ease(.24,.0,y)*np.sign(angle)+.016*np.sin(11.33*y+i)
        path=fan_shape(u,y)
        width=(.025 if small else .0194)*(1.-y*.921)*(1.+.177*lod)
        p=stem(path,width[:,None],q,np.array([0.,1.,0.]))
        pigment=dye(y[:,None])*(.73+.16*np.cos(q))[...,None]
        skin(m,p,pigment,.638,CORAL)


def fan(m,lod):
    foot(m,118,lod,(.442,.353,.229))
    web(m,lod,False)
    with m.at((146.,134.,0.),(8.,14.,55.),(.521,.521,.531)):
        web(m,lod,True)
    sponge(m,[-.186,-.154,.071],.637,np.array([-.362,-.41,0.]),156,lod,[203,126,37])


@lru_cache(maxsize=1)
def maze():
    """Relax a band-limited field into intertwining coral ridges.

    The radial spectrum controls mean spacing. Repeated saturation excludes
    narrow fingers and breaks up long parallels.
    """
    size=160
    rng=np.random.default_rng(411)
    f=np.fft.fftfreq(size)
    r=np.hypot(f[:,None],f[None,:])
    density=np.exp(-((r-.091)/.044)**2)
    density[0,0]=0.
    x=rng.normal(size=(size,size))
    for _ in range(31):
        x=np.fft.ifft2(np.fft.fft2(np.tanh(x*1.52))*density).real
        x/=x.std()
    return x


def lobe(m,origin,radii,lod,small=False):
    """Project the maze over the entire living cap without a polar seam."""
    n=([44,24,12,8] if small else [138,57,24,12])[lod]
    h=([23,10,6,4] if small else [48,23,10,6])[lod]
    q=turn(n)
    v=np.linspace(-.796,pi/2.-.027,h)[:,None]
    x,y,z=combine(np.cos(v)*np.cos(q),np.cos(v)*np.sin(q),np.sin(v)).transpose(2,0,1)
    sea=grain(2.81*x,2.51*y,z*2.08,24)
    fine=grain(17.46*x,16.58*y,z*14.77,47)
    a=pi*.5-v
    diam=(17.71 if small else 42.07)*(.57*a+.43*np.sin(a))
    uv=combine(78.+np.cos(q)*diam,67.+np.sin(q)*diam,0.)[:,:,:2].transpose(2,0,1)
    field=gaussian_filter(maze(),[.0,1.34,2.32,3.8][lod])
    t=map_coordinates(field,uv,order=3,mode='wrap')
    rib=ease(-1.42,1.43,t)
    groove=ease(-.93,-1.712,t)
    # Broad grooves round away from the crown of the dome.
    relief=1.+.034*t-.011*t**3+.0117*rib+.003*groove
    relief=mix(1.,relief,ease(-.67,-.23,v))
    radius=relief+.053*sea+.008*fine
    p=origin+combine(x*radius,y*radius,z*radius-.087*x+.14*y)*radii
    dark=[65,49,26] if not small else [42,56,46]
    bright=[184,139,51] if not small else [99,163,108]
    color=tint(dark,bright,.093+.907*rib)
    color=tint(color,[237,186,81],ease(.062,1.23,t)*.373)
    tone=.839+.179*sea+.217*fine+.156*ease(-.39,.54,v)
    color*=tone[...,None]
    skin(m,p,color,.65-.057*sea,CORAL)


def labyrinth(m,lod):
    foot(m,81,lod,(.516,.422,.23))
    lobe(m,[-.11,.041,.216],[.412,.371,.36],lod)
    lobe(m,[.292,.169,.125],[.214,.219,.206],lod,True)
    sponge(m,[.394,-.183,.047],.875,np.array([.446,-.206,0.]),297,lod,[71,49,117])


def blade(m,path,width,twist,phase,lod,tones,grass):
    """Fold a pair of cambered surfaces along a gently twisted midrib.
    Edges meet at the margin. Keep the two faces' normals independent so
    the reverse of a blade catches light at grazing angles."""
    h=len(path)
    n=([4,3,3,2] if grass else [6,4,3,2])[lod]
    t=np.linspace(0.,1.,h)[:,None]
    u=np.linspace(-1.,1.,n)[None,:]
    front=unit(np.gradient(path,axis=0))
    ref=np.array([cos(phase),sin(phase),0.])
    if abs(np.dot(ref,front[0]))>.9:ref=Z
    a,b=frames(path,ref)
    turn=twist*t+.17*np.sin(5.33*t+phase)
    right=a*np.cos(turn)+b*np.sin(turn)
    up=b*np.cos(turn)-a*np.sin(turn)
    wave=np.sin(5.41*t+phase)*.71+np.cos(8.13*t+1.6*phase)*.27
    broken=1.-.77*ease(.93,1.,t)
    if grass:
        radius=(.511+.42*np.sin(.516+t*3.23))*broken
    else:
        radius=.163+.99*np.sin(pi*t)**.66
        radius*=1.+.112*np.sin(t*17.+phase)
    edge=.067*np.cos(t*23.56+phase)+.093*np.sin(t*16.8+1.34*phase)
    r=radius*width*(1.+u*edge*(.21 if grass else 1.))
    bend=(.31+.156*wave)*r*u*u+.047*r*wave
    if not grass:
        bend+=r*.067*np.cos(17.2*t+phase)*u*u
    surf=path[:,None,:]+right[:,None,:]*(r*u)[...,None]+up[:,None,:]*bend[...,None]
    thickness=np.minimum(r*.141,.00116)*(1.-u*u)*np.sin(pi*t)**.28
    pigment=tint(tones[0],tones[1],ease(-.16,.99,t+.083*wave))
    streaks=.061*np.sin(18.*t+phase)+.082*np.sin(7.*u+3.1*phase)
    pigment=pigment*(.83+.18*(1.-np.abs(u))+.197*wave+streaks)[...,None]
    pigment=tint(pigment,[224,174,75],.32*ease(.916,1.04,t+.14*np.sin(phase)))
    i=np.arange(h-1)[:,None]*n+np.arange(n-1)[None,:]
    # Select the diagonal with the larger inscribed faces on the folded
    # side of a blade. This keeps coarse blades from folding through a tip.
    quads=np.stack((i,i+1,i+n,i+n+1),axis=2).reshape((-1,4))
    a,b,c,d=surf.reshape((-1,3))[quads].transpose(1,0,2)
    ref=unit(np.cross(d-a,c-b))
    def area(x,y,z):
        return np.sum(np.cross(y-x,z-x)*ref,axis=1)
    first=np.minimum(area(a,b,c),area(c,b,d))
    other=np.minimum(area(a,b,d),area(a,d,c))
    faces0=quads[:,[0,1,2,2,1,3]]
    faces1=quads[:,[0,1,3,0,3,2]]
    triangles=np.where((first>other)[:,None],faces0,faces1).reshape((-1,3))
    uv=np.stack((np.broadcast_to(t,(h,n))*np.sum(np.linalg.norm(np.diff(path,axis=0),axis=1)),
                 u*r),axis=2).reshape((-1,2))
    for sign in (-1,1):
        p=surf+sign*thickness[...,None]*up[:,None,:]
        normal=sign*unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
        faces=triangles if sign==1 else triangles[:,::-1]
        m.add(p.reshape((-1,3))*1000.,faces,KELP,normal.reshape((-1,3)),uv*1000.)
        m.v[-1][:,12:]=pigment.reshape((-1,3))*(1.+sign*.038)


def forest(m,lod):
    foot(m,441,lod,(.362,.283,.182))
    rng=np.random.default_rng(433)
    for i in range(7):
        a=i*GOLDEN+.941
        origin=radial(a)*rng.uniform(.021,.167)+Z*.042
        radius=rng.uniform(.09,.39)
        length=[1.443,1.183,1.334,1.077,.861,.795,.716][i]
        flow=np.array([.213,.086,0.])
        tones=([57,59,26],[154,155,54]) if i%2 else ([56,57,25],[192,141,54])
        def stipe(t):
            t=np.asarray(t)[...,None]
            heel=.047*np.sin(2.54*pi*t)*radial(a+.114)
            drift=radial(a)*radius*(.37*t+.75*np.sin(pi*t*.51))
            return origin+length*t*Z+heel+drift+flow*t*t
        if lod<3 or i<5:
            t=np.linspace(0.,1.,[15,9,6,4][lod])
            col=tint(tones[0],tones[1],t*.65)
            rad=(.0136-.0075*t)*(1.+lod*.221)
            rod=stem(stipe(t),rad[:,None],turn([7,5,4,3][lod]))
            skin(m,rod,col[:,None,:],.543,KELP)
        count=9-i//2
        for j in range(count):
            u=.147+.853*j/(count-1)
            angle=a+j*GOLDEN+rng.uniform(-.31,.31)
            phase=rng.random()*2.*pi
            twist=rng.uniform(-1.51,1.73)
            size=rng.uniform(.334,.609)
            wide=rng.uniform(.029,.059)
            lift=rng.uniform(.584,.817)
            pitch=rng.uniform(-.166,.149)
            if lod==2 and j%2 and j!=count-1:continue
            if lod==3 and (i>=5 or (j%3!=0 and j!=count-1)):continue
            t=np.linspace(0.,1.,[14,8,5,4][lod])[:,None]
            offset=radial(angle)
            radius0=offset*.003
            limb=.71*t-.219*t*t+.036*np.sin(t*6.28)
            wobble=.046*radial(angle+1.571)*np.sin(2.*pi*t)
            path=stipe(u)+radius0+size*(limb*offset+wobble+
                  (lift*t+pitch*t*t)*Z+1.26*flow*t*t)
            if lod==0 or lod==1 and j%2==0:
                axis=unit(path[1]-path[0])
                center=stipe(u)+axis*.023
                with m.at(center*1000.,basis(axis)):
                    m.ball((0.,0.,0.),(36.,16.,15.),KELP.hue('9d8137'),8 if lod==0 else 5,5 if lod==0 else 3)
            blade(m,path,wide*(1.+.123*lod),twist,phase,lod,tones,False)


def meadow(m,lod):
    foot(m,244,lod,(.519,.459,.157))
    rng=np.random.default_rng(621)
    for i in range(16):
        a=i*GOLDEN+.389
        origin=radial(a)*np.sqrt(i)*.111+Z*.013
        size=.93-.029*i
        for j in range(9):
            b=a+j*GOLDEN+rng.uniform(-.38,.38)
            phase=rng.random()*2.*pi
            twist=rng.uniform(-1.46,2.14)
            length=size*rng.uniform(.548,.975)
            width=rng.uniform(.0136,.0274)
            old=rng.random()<.127
            lean=rng.uniform(.094,.613)
            if j>[8,6,1,0][lod]:continue
            t=np.linspace(0.,1.,[11,7,5,4][lod])[:,None]
            if old:length*=.643
            sway=(np.sin(phase+2.*pi*t)-sin(phase))*.029
            drift=np.array([.19,.12,0.])*t*t
            foot0=radial(b)*(.027+.132*t)
            path=origin+foot0+length*(Z*(t-.291*t**2*lean)+
                radial(b)*lean*t*t+sway*radial(b+1.54)+drift)
            colors=([47,63,38],[139,167,61]) if i%3 else ([35,56,40],[67,153,87])
            if old:colors=([83,53,28],[191,132,48])
            blade(m,path,width*(1.+.417*lod),twist,phase,lod,colors,True)


def build(stage=False,samples=42):
    variants=[
        ('coral0',staghorn),('coral1',shelves),('coral2',fan),('coral3',labyrinth),
        ('kelp0',forest),('kelp1',meadow)
    ]
    for name,make in variants:
        for lod in range(4):
            m=Mesh(lod)
            make(m,lod)
            save(m,name,lod,min(samples,[40,24,14,9][lod]),.188,.556,stage=stage)
