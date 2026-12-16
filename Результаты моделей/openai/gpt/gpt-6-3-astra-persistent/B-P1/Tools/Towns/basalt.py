"""Eroded sea stacks from implicit rock volumes.

A regular surface net keeps the cave, eroded rock and shoreline continuous.
The three resolutions are resampled from the same world-space strata, so a
weathering band, overhang or dark patch does not change location with distance.
"""
from functools import lru_cache
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from forge import *

LAND='coast'
SEA='stack'
LINK='crown'
LOW=-37.8
HIGH=-20.8
LOWER_Y=(13.21,10.173,7.136)
TREADS=34
WIDTH=3.037
STEP=.242
RUN=(HIGH-LOW)/TREADS
CAVE_FLOOR=2.49
RISE=STEP*TREADS
SADDLE=CAVE_FLOOR+RISE*3
LANDING_X=-19.218
START_X=-39.148
TRAIL_END=31.668
FIRST_STEP=LOW
ASHSTONE=Mat('837563',.877,.008,tex=6,scale=.154)


def spine(x):
    return SADDLE+2.938*np.maximum(0.,np.cos(np.pi*np.clip(x,-18.,18.)/36.))**1.817


def staircase(x,level):
    t=np.clip((x-LOW)/(HIGH-LOW),0.,1.)
    return CAVE_FLOOR+RISE*(level+(1.-t if level==1 else t))


def cave(x):
    # Width and centreline of the salt grotto at longitudinal position x.
    dome=np.exp(-((x+29.7)*.154)**2)
    return .542*np.sin((x+31.1)*.243),3.542+1.728*dome,5.597+2.445*dome


@lru_cache(maxsize=24)
def block(seed):
    return np.random.default_rng(seed).uniform(-1,1,(43,43,43)).astype(np.float32)


def field(x,y,z,length,seed):
    """Trilinear value noise sampled in the local geological coordinate frame."""
    sx,sy,sz=length if isinstance(length,tuple) else (length,length,length)
    return ndimage.map_coordinates(block(seed),[x/sx+14,y/sy+18,z/sz+10],
                                   order=1,mode='grid-wrap',prefilter=False)


def upper(a,b,r):
    h=np.maximum(.0,r-abs(a-b))
    return np.maximum(a,b)+h*h*(.25/r)


def lower(a,b,r):
    return -upper(-a,-b,r)


def chunk(x,y,a,b,r):
    u,v=abs(x)-a+r,abs(y)-b+r
    return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)-r


def igneous(x,y,z):
    # Plunging strata crossed by vertical cooling joints. A thin deposit
    # of soft ash is cut back further than the tougher intervening lava.
    layer=z+.0785*x-.061*y+.336*np.sin(.243*x+.146*y)+.367*field(x,y,z,6.886,18)
    coarse=field(x,y,z,(5.14,5.73,6.71),56)
    joints=field(x,y,z,(1.753,1.968,8.689),91)
    weather=field(x,y,z,1.552,12)
    groove=np.exp(-3.676*(np.mod(layer+2.09,4.18)-2.09)**2)
    bite=field(x,y,layer,(5.24,5.86,1.187),14)
    cover=.291*np.sin(1.337*layer)+.453*groove+.551*bite
    weakness=1.852*coarse+.775*joints+.437*weather+cover
    return weakness,layer


def shape(x,y,z,part):
    weather,layer=igneous(x,y,z)
    swell=np.exp(-((z-1.36)/1.327)**2)
    cliff=.616*weather
    if part==LAND:
        # The old caldera rim leans away from the prevailing waves.
        xu=x+28.577-.063*(z-8.194)
        yu=y+.983+.047*(z-13.941)
        radius=12.761-.099*np.maximum(z,0)-.014*np.maximum(z-14,0)**2
        core=chunk(xu,yu,12.41-.041*np.maximum(z,0),radius,6.328)
        core=upper(core,z-31.872-.772*weather+.038*(xu-1.71)**2+.043*(yu+1.82)**2,2.4)
        tooth=chunk(x+24.813,y+6.483,5.518,4.81,2.373)
        tooth=upper(tooth,z-33.182+.124*(x+24.813)**2+.248*(y+6.483)**2,1.921)
        body=lower(core,tooth,2.641)+weather+1.094*swell
        for cx,cy,r,h in ((-36.63,-11.21,4.464,13.412),(-28.36,-13.02,3.126,6.771),
                          (-20.943,-10.851,3.613,22.591),(-18.773,-7.484,2.83,18.96)):
            spire=np.hypot(x-cx,y-cy)-r+.033*np.maximum(0,z)
            body=lower(body,upper(spire,z-h,.932)+cliff,.498)
        # The stairway follows shelves in the outside flank. Preserve small
        # ledges between the switchbacks, but keep the flight paths clear.
        ledge=chunk(x+28.891,y-9.26,11.67,5.833,1.526)
        ledge=upper(ledge,z-27.582,1.1)
        body=lower(body,ledge+.512*weather,1.24)
        for i,cy in enumerate(LOWER_Y):
            face=y-(cy-.5*WIDTH)+.472*cliff
            clip=np.minimum(face,z-staircase(x,i)+.211)
            body=np.maximum(body,clip)
        # Chamfered shore shelf visible at the water exit of the cave.
        shelf=chunk(x+28.69,y,12.543,5.04,1.117)
        body=np.minimum(body,np.maximum(shelf+.093*weather,z-2.423))
        cy,rise,height=cave(x)
        ry=rise+.318*weather
        height=height+.636*weather
        roof=CAVE_FLOOR+.217*height
        hole=((abs((y-cy)/ry)**2.41+abs((z-roof)/(.777*height))**2.41)**(1/2.41)-1)*rise
        # The coarse net must stay below the continuous walkable rock shelf.
        hole=np.maximum(hole,CAVE_FLOOR-.352-z)
        body=np.maximum(body,-hole)
        body=np.maximum(body,np.minimum.reduce((x+21.324,y+2.917,z-SADDLE+.251)))
        body=upper(body,x+15.892+.261*weather+1.151*np.exp(-((z-3.1)/5.89)**2),.897)
        body=np.maximum(body,-41.214-x+.249*weather)
    elif part==SEA:
        xu=x-28.743+.058*(z-13.)
        yu=y-1.118-.077*(z-14.)
        core=chunk(xu,yu,12.257-.089*np.maximum(0,z),13.461-.128*np.maximum(z,0),7.618)
        core=upper(core,z-29.181+.052*(xu+1.973)**2+.031*(yu-.828)**2,2.631)
        bluff=chunk(x-21.938,y+2.917,5.352,8.773,3.717)
        bluff=upper(bluff,z-27.949+.033*(x-21.938)**2+.028*(y+2.917)**2,2.714)
        horn=chunk(x-32.094,y-5.156,4.646,3.656,1.853)
        horn=upper(horn,z-33.373+.131*(x-32.358)**2+.137*(y-5.179)**2,2.058)
        outer=lower(lower(core,bluff,2.793),horn,1.829)
        body=outer+weather+1.462*swell
        # Broken, partly submerged remnants of the downfallen cliff.
        for cx,cy,r,h in ((36.49,-7.118,4.754,14.74),(21.457,10.123,4.681,12.917),
                          (36.14,11.848,3.879,7.861),(27.533,-12.117,3.277,9.169)):
            stone=np.hypot(x-cx,y-cy)-r+.026*np.maximum(0.,z)
            stone=upper(stone,z-h,1.165)+cliff
            body=lower(body,stone,.667)
        body=upper(body,16.217-x+.279*weather+1.256*np.exp(-((z-9.83)/6.814)**2),1.312)
        body=np.maximum(body,x-41.148+.198*weather)
        body=np.maximum(body,np.minimum.reduce((x-16.,32.91-x,2.067-abs(y),z-SADDLE+.141)))
        # Embed the final shelf of the path in the sea stack.
        shelf=upper(chunk(x-25.215,y,7.967,3.161,1.318),z-SADDLE+.193,.91)
        body=lower(body,shelf+.074*weather,.443)
    else:
        cy=.717*np.sin(x*.271+.428)-.373
        ry=5.583+.824*np.sin(x*.428)+.00552*x*x
        centre=abs(y-cy)
        # The central opening is deliberately high enough for the island VTOL.
        bottom=24.112-4.414*(abs(x)/18)**2.4+.047*centre**2
        top=spine(x)+.79-.021*centre**2
        sides=upper(centre-ry+.747*weather,abs(x-.328)-21.977+.43*weather,2.229)
        body=upper(upper(sides,bottom-z+.794*weather,1.771),z-top+cliff,1.313)
        body=np.maximum(body,np.minimum(15.791-abs(x),20.853-z))
        # Smooth path through a crown of irregular, higher shoulders.
        shelf=z-spine(x)+.164-1.153*np.maximum(0.,abs(y)-1.539)
        body=np.maximum(body,np.minimum(2.718-abs(y),shelf))
        body=np.maximum(body,np.minimum.reduce((-16.-x,y+1.876,z-SADDLE+.23)))
    body=np.maximum(body,abs(y)-16.074+.155*weather)
    return np.maximum(body,-28.-z)


def extract(part,resolution):
    """One surface-net vertex per crossed cell and a quad around each crossing."""
    a,b={LAND:(-44.,-12.),SEA:(12.,44.),LINK:(-26.,26.)}[part]
    x=np.arange(a,b+resolution,resolution,dtype=np.float32)
    y=np.arange(-19.,19.+resolution,resolution,dtype=np.float32)
    z=np.arange(11 if part==LINK else -6.,39.+resolution,resolution,dtype=np.float32)
    if part!=LINK:
        z=np.concatenate((np.array([-31.,-26.,-20.,-14.,-10.],dtype=np.float32),z))
    xx,yy,zz=np.meshgrid(x,y,z,indexing='ij')
    samples=shape(xx,yy,zz,part)
    del xx,yy,zz
    inside=samples<0
    boundary=inside[0].any() or inside[-1].any() or inside[:,0].any() or inside[:,-1].any()
    if boundary or inside[:,:,0].any() or inside[:,:,-1].any():
        raise ValueError(f'Unbounded volcanic surface {part} at resolution {resolution}')
    nx,ny,nz=samples.shape
    strides=(ny*nz,nz,1)
    count=np.zeros(samples.size,dtype=np.int32)
    vertex=np.zeros((samples.size,3),dtype=np.float64)
    quads=[]
    for axis,offset in enumerate(strides):
        idx=np.where(np.diff(inside,axis=axis))
        start=np.ravel_multi_index(idx,inside.shape)
        a=samples.ravel()[start]
        b=samples.ravel()[start+offset]
        u=a/(a-b)
        point=np.stack([x[idx[0]],y[idx[1]],z[idx[2]]],axis=1).astype(float)
        coords=(x,y,z)[axis]
        point[:,axis]+=u*(coords[idx[axis]+1]-coords[idx[axis]])
        i,j=strides[(axis+1)%3],strides[(axis+2)%3]
        corners=np.stack([start-i-j,start-j,start,start-i],axis=1)
        for k in range(4):
            q=corners[:,k]
            vertex[q]+=point
            count[q]+=1
        corners[a>=0]=corners[a>=0,::-1]
        quads.append(corners)
    used=np.flatnonzero(count)
    # Pull just inside a cell to avoid a sliver where a joint meets a corner.
    idx=np.unravel_index(used,samples.shape)
    mid=np.column_stack([(a[i]+a[i+1])*.5 for a,i in zip((x,y,z),idx)])
    vertex=vertex[used]/count[used,None]*.913+mid*.087
    if part==LAND and resolution>1.5:
        # The coarsest net averages the floor and wall vertices. Sink that
        # rounded junction into the shelf so it cannot cover a supply cache.
        vx,vy,vz=vertex.T
        d=np.clip((3.917-np.abs(vy)),0.,1.)*np.clip((3.475-vz)*1.357,0.,1.)
        vertex[:,2]-=.352*d*np.clip((vz-.63)*1.4,0.,1.)
    table=np.zeros(count.shape,dtype=np.int32)
    table[used]=np.arange(len(used),dtype=np.int32)
    q=table[np.concatenate(quads)]
    # Follow the shorter diagonal through the roughest parts of a cliff face.
    p=vertex[q]
    alt=np.sum((p[:,0]-p[:,2])**2,axis=1)>np.sum((p[:,1]-p[:,3])**2,axis=1)
    q[alt]=q[alt][:,[1,2,3,0]]
    tris=q[:,[0,1,2,0,2,3]].reshape(-1,3)
    # Erosion can detach tiny slivers. This is a fixed landscape asset, so
    # retain only the connected volume of each independently cut rock mass.
    graph=coo_matrix((np.ones(tris.size,dtype=np.int8),(tris.ravel(),tris[:,[1,2,0]].ravel())),
                     shape=(len(vertex),len(vertex)))
    size,labels=connected_components(graph,directed=False)
    if size>1:
        keep=labels==np.argmax(np.bincount(labels))
        remap=np.cumsum(keep)-1
        tris=remap[tris[keep[tris[:,0]]]]
        vertex=vertex[keep]
    return vertex,tris


def colors(points,normals):
    """Banded lava, pale ash seams, saline tide marks and vegetated shoulders."""
    x,y,z=points.T
    weather,layer=igneous(x,y,z)
    joints=field(x,y,z,(1.451,1.637,7.082),37)
    wet=field(x,y,z,3.157,62)
    scales=field(x,y,z,.859,63)
    strata=.5+.5*np.sin(layer*1.381+.633*wet)
    mix=np.clip(1.433*strata+.683*wet+.221*joints-.331,0.,1.)[:,None]
    c=np.array([73.,74.,71.])+mix*np.array([23.,15.,11.])
    c*=1.+(.097*weather+.231*joints+.126*scales)[:,None]
    def paint_layer(a,shade):
        nonlocal c
        m=np.clip(a,0,1)[:,None]
        c=c*(1.-m)+m*np.asarray(shade)
    ash=np.exp(-8.435*(np.mod(layer+2.09,4.18)-2.09)**2)
    paint_layer(ash*.523,(149,131,105))
    paint_layer((1.823+wet*.431-z)*1.527,(50,53,44))
    paint_layer(1.-1.25*abs(z-2.18+.397*wet),(127,117,91))
    paint_layer((-z-.642)*.44,(45,50,53))
    # Sun-facing slopes support lichens and mats of coastal grass.
    normal=normals[:,2]
    moss=(.53*wet+.248*joints+.687*normal-.176)*1.64
    moss*=np.clip((z-2.34)*.366,0.,1.)
    shade=np.column_stack([77+17*scales,84+17*scales,47+17*scales])
    paint_layer(moss,shade)
    high=(normal-.519+.258*wet+.066*scales)*2.717*np.clip((z-17.)*.116,0.,1.)
    green=np.column_stack([88+17*joints+16*wet,107+19*joints+15*wet,49+14*joints])
    paint_layer(high,green)
    return np.clip(c.round(),25,202).astype(int)


class Cliff:
    """Surface data and placement queries for plants, outcrops and debris."""
    def __init__(self,g,part):
        self.part=part
        resolution=(.621,1.119,1.867)[g.lod]
        self.points,self.tris=extract(part,resolution)
        self.faces=self.points[self.tris]
        self.lo=self.faces.min(axis=1)
        self.hi=self.faces.max(axis=1)
        a,b,c=self.faces.transpose(1,0,2)
        n=np.cross(b-a,c-a)
        n/=np.maximum(1.e-12,np.linalg.norm(n,axis=1))[:,None]
        normals=np.zeros_like(self.points)
        for i in range(3):
            np.add.at(normals,self.tris[:,i],n)
        normals/=np.maximum(1.e-12,np.linalg.norm(normals,axis=1))[:,None]
        tint=colors(self.points,normals)
        # Use a common world projection per rock face. Hard joints keep their
        # own normals, with smoothing confined to the shallower angles.
        axis=np.abs(n).argmax(axis=1)
        blend=.727 if g.near else .876
        q=normals[self.tris]
        d=(n[:,None,:]*q).sum(axis=2)
        t=np.where(d>.879,1.,np.where(d>.635,blend,.117))
        mixed=q*t[:,:,None]+n[:,None,:]*(1-t[:,:,None])
        mixed/=np.maximum(1.e-12,np.linalg.norm(mixed,axis=2))[:,:,None]
        self.normal=n
        coords=self.points
        # A low-frequency distortion prevents the repeated rock photograph
        # from lining up into a ladder of identical cracks on tall exposures.
        x,y,z=coords.T
        texture=np.column_stack([x+.068*y-.153*z+.724*field(x,y,z,4.738,17),
                                 y-.132*x+.157*z+.746*field(x,y,z,4.136,82),
                                 z-.096*y+.073*x+.614*field(x,y,z,3.759,29)])
        part=g.current
        mats=[ASHSTONE.other(tuple(v)) for v in tint.tolist()]
        # Preserve smooth vertices where colour, normal and projection agree.
        for i,tri in enumerate(self.tris):
            k=int(axis[i])
            u,v=(1,2) if k==0 else (0,2) if k==1 else (0,1)
            ids=[]
            for j,idx in enumerate(tri):
                p=coords[idx]
                uv=(texture[idx,u],texture[idx,v])
                ids.append(part.point(p,mixed[i,j],uv,mats[idx]))
            part.tri.append(tuple(ids))

    def ray(self,a,b,axis=2,side=1,limit=None):
        """Surface crossing along the chosen axis, in world coordinates."""
        i,j=(1,2) if axis==0 else (0,2) if axis==1 else (0,1)
        mask=(self.lo[:,i]<=a)&(self.hi[:,i]>=a)&(self.lo[:,j]<=b)&(self.hi[:,j]>=b)
        if not mask.any():
            return None
        p,q,r=self.faces[mask].transpose(1,0,2)
        d=q-p
        e=r-p
        det=d[:,i]*e[:,j]-e[:,i]*d[:,j]
        det=np.where(abs(det)<1.e-11,1.e-11,det)
        u=((a-p[:,i])*e[:,j]-(b-p[:,j])*e[:,i])/det
        v=(d[:,i]*(b-p[:,j])-d[:,j]*(a-p[:,i]))/det
        z=p[:,axis]+d[:,axis]*u+e[:,axis]*v
        good=(u>=0)&(v>=0)&(u+v<=1)
        if limit is not None:
            good&=z<limit if side==1 else z>limit
        if not good.any():
            return None
        return float(z[good].max() if side==1 else z[good].min())


def joint(g,x,y,base,h,r,lean,seed,wet=True,solid=True):
    """Prismatic basalt exposed where waves have removed the surrounding ash.

    The broached top and the undercut tide band are separate charts, so steep
    facets can take a visibly striated texture without stretching the cap.
    """
    sides=6 if g.mid else 5
    start=seed*.962
    main=ASHSTONE.other(('605b52','52514c','67615a','585959','6a6052')[seed%5]).vary(seed,.114)
    crown=ASHSTONE.other('8a7f68').vary(seed+528,.169)
    depth=h-base
    rim=min(.231*r,.124*depth)
    origin=(x,y,base)
    dx,dy=lean
    ax,ay=.467*cos(start),.331*sin(start)
    target=(x+dx,y+dy,h)
    rings=[]
    profile=[(0.,1.128)]
    if g.near and wet and h>3.1:
        profile+=[((1.69-base)/depth,1.021),((2.163-base)/depth,1.028)]
    if g.mid and (not wet or h>4.8):
        profile.append((1-rim/depth,.949))
    profile.append((1.,.852 if g.mid else .913))
    for k,(t,size) in enumerate(profile):
        ring=[]
        for i in range(sides):
            a=start+tau*(i+.219*noise(seed,i,31))/sides
            radius=r*size*(.873+.131*noise(seed,i,17))
            vx,vy=radius*cos(a),radius*sin(a)
            if t>.823:
                dz=(ax*vx+ay*vy+.217*r*(noise(i,seed,41)-.5))*min(1.,.534*depth/r)
            elif t>0:
                dz=.323*(noise(i,seed,19)-.5)
            else:
                dz=0.
            p=lerp(origin,target,t)
            ring.append(add(p,(vx,vy,dz)))
        rings.append(ring)
    for k,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(sides):
            j=(i+1)%sides
            u,v=a[i],a[j]
            m=main.vary(seed+i*.533,.081)
            color=(.718,.871,1.074,1.031)
            if wet and len(rings)>3:
                if k==0:
                    m=m.other('394137')
                elif k==1:
                    m=m.tint(1.116)
                    color=(.622,.678,1.116,1.034)
                elif k==2:
                    color=(.829,.817,1.051,1.066)
            if k==len(rings)-2 and len(rings)>2:
                m=crown.tint(.817)
            side=unit((v[0]-u[0],v[1]-u[1],0))
            verts=(u,v,b[j],b[i])
            uv=[(dot(side,p)*1.61,p[2]*.74+.08*dot(side,p)) for p in verts]
            g.poly(verts,m,uv=uv,tints=color)
    p=add(target,(0,0,.117*r))
    for i in range(sides):
        g.poly((rings[-1][i],rings[-1][(i+1)%sides],p),crown,Z,
               tints=(.957,1.019,1.136))
    if g.near and solid:
        mid=lerp(origin,target,.5)
        g.solid(mid,(1.347*r+.514*abs(dx),1.347*r+.514*abs(dy),depth))


def faults(g):
    # Neighbouring groups lean in different directions, tracking the fallen
    # rim. Individual columns are deliberately staggered across the fault.
    ridges=[
        (-37.32,-12.67,1.81,10.31, .54,-.84),
        (-35.09,-13.97,1.69,12.41, .67,-.62),
        (-33.12,-14.33,1.28,7.23, .53,-.42),
        (-31.37,-14.58,1.31,5.86, .77,-.32),
        (-30.14,-14.12,1.34,8.35, .63,-.44),
        (-25.61,-12.36,1.76,9.52,-.72,-.63),
        (-23.86,-13.61,1.67,5.25,-.26,-.77),
        (-22.24,-13.96,1.53,7.92,-.52,-.55),
        (-20.32,-12.31,1.74,17.42,-.77,-1.69),
        (-18.67,-11.33,1.37,16.76,-.47,-1.23),
        (-17.98,-10.65,1.43,11.31,-.27,-1.06),
        (18.67,11.28,1.69,9.36, .12,.79),
        (19.87,12.68,1.73,15.28, .54,1.82),
        (21.66,13.47,1.31,16.64, .71,1.46),
        (23.41,13.76,1.23,11.84, .48,1.26),
        (24.47,14.18,1.59,6.17, .27,.41),
        (30.88,12.73,1.73,9.66, -.36,.81),
        (32.74,13.41,1.46,7.89, -.34,.67),
        (34.55,14.29,1.51,5.68, -.42,.61),
        (35.96,14.77,1.49,4.14, -.31,.33),
        (38.78,10.17,1.84,5.78, 1.17,.71),
        (39.82,8.51,1.63,9.17, .58,1.26),
        (40.21,6.36,1.42,11.43, .41,1.36),
        (38.84,4.43,1.84,12.13, 1.14,1.57),
        (35.83,-11.54,1.73,5.84,1.33,-.83),
        (33.95,-12.12,1.58,6.87,1.46,-1.16),
        (32.26,-12.93,1.63,18.16,2.38,-1.629),
        (30.78,-13.57,1.44,15.19,1.97,-1.09),
        (28.86,-13.61,1.47,10.92,1.29,-.77),
        (26.77,-13.87,1.63,12.13,1.58,-.94),
        (25.22,-13.72,1.17,5.59,.78,-.42),
        (23.68,-13.13,1.38,4.78,.57,-.61),
        (22.68,-12.73,1.41,7.15,.88,-.73),
        (20.81,-11.48,1.78,11.77,.67,-1.06),
        (19.36,-10.18,1.38,6.17,.46,-.71),
        (17.34,-8.51,1.28,4.41,.76,-.39)]
    for i,(x,y,r,h,dx,dy) in enumerate(ridges):
        joint(g,x,y,-4.517,h,r,(dx,dy),371+i)
