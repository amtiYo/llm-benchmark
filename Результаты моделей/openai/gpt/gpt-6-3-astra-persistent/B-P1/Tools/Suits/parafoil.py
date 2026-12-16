"""Pattern-cut ram-air canopies shared by pilots and the orbital supply sling."""
from markings import *

TEAL = Surface('0f7178',.63,.036,tex=3,scale=.65)
SKY = TEAL.hue('12a8ae')
NAVY = TEAL.hue('112833')
IVORY = TEAL.hue('e6ead9')
CORAL = TEAL.hue('e85a26')
GOLD = TEAL.hue('fbb622')
GOLD_ALT = TEAL.hue('f18d23')
BIND = Surface('25383f',.57,.14,tex=3)
TAPE = Surface('a3b2a7',.56,.12,tex=3)
SHADE = Surface('172126',.72,.1,tex=3)
VENT = Surface('0a1012',.78,.06,tex=3)
CELLS=10
SEAM=900
HALF=4500
XS=np.array([-1790,-1640,-1380,-1120,-1000,-710,-350,0,370,750,1000,1170,1350,1500,1610,1700,1770])
HIGH=np.array([17,68,124,201,235,310,358,403,434,443,431,406,376,339,307,264,224])
LOW=np.array([-12,-8,-2,0,0,-12,-12,-10,-6,0,0,7,17,28,44,55,72])
SOCKETS=[(-1000.,.2),(1000.,.2),(-1000.,.6),(1000.,.6),(-1000.,1.),(1000.,1.)]


def plan(x,s):
    return x*(1-.17*s*s)-180*s*s, HALF*s, -1070*s*s-180*s**4


def socket(x,s):
    wx,wy,wz=plan(x,s)
    return np.array([wx,wy,wz-180])


def cloth(x,y,top):
    x,y=np.broadcast_arrays(x,y)
    s=y/HALF
    wx,wy,wz=plan(x,s)
    # Air loading rounds each cell between the rib seams.
    f=((y+HALF)/SEAM)%1
    fullness=np.maximum(np.sin(np.pi*f),0)**.81
    bell=np.maximum(0,1-(x/1850)**2)**.52
    a=np.interp(x,XS,HIGH if top else LOW)
    expansion=(100 if top else -78)*bell*fullness
    z=wz+(a+expansion)*(1-.18*s*s)
    # Small scallops in the trailing edge accentuate the pressurized sections.
    wx=wx+np.where(x<-1380,-74*fullness*np.clip((-x-1380)/390,0,1),0)
    return np.stack((wx,wy,z),-1)


def emit_grid(m,q,mat,flip=False,uv=None,shade=None):
    rows,cols=q.shape[:2]
    i=np.arange(rows-1)[:,None]*cols+np.arange(cols-1)[None,:]
    t=np.stack([i,i+cols,i+cols+1,i,i+cols+1,i+1],axis=2).reshape((-1,3))
    n=unit(np.cross(np.gradient(q,axis=0),np.gradient(q,axis=1)))
    if uv is None:
        uv=q[:,:,:2]
    if flip:
        n=-n
        t=t[:,::-1]
    m.add(q,t,mat,n,uv,shade)


def sail(x,y,top,lod):
    # Evaluate the triangulated cloth, rather than a smooth sheet, for printed
    # markings. This keeps the ink touching the nylon along every scallop.
    xp=x.ravel();yp=y.ravel()
    xvis=XS if lod==0 else XS[[0,2,4,6,8,10,12,14,16]]
    dy=SEAM/(8 if lod==0 else 4)
    xi=np.clip(np.searchsorted(xvis,xp,side='right')-1,0,len(xvis)-2)
    x0,x1=xvis[xi],xvis[xi+1]
    y0=np.floor((yp+HALF)/dy)*dy-HALF
    y1=y0+dy
    a=(xp-x0)/(x1-x0)
    b=(yp-y0)/dy
    p=cloth(x0,y0,top)
    q=cloth(x1,y1,top)
    u=cloth(x1,y0,top)
    v=cloth(x0,y1,top)
    z=p[:,2]*(1-np.maximum(a,b))+q[:,2]*np.minimum(a,b)+u[:,2]*np.maximum(0,a-b)+v[:,2]*np.maximum(0,b-a)
    xy=cloth(xp,yp,top)
    xy[:,2]=z+(11. if top else -11.)
    return xy.reshape((*x.shape,3))


def insignia(m,supply,top,lod):
    decals=Mesh()
    mat=NAVY if supply else IVORY
    if top:
        title='SUPPLY' if supply else 'RIPTIDE'
        text(decals,title,0,-65,710 if supply else 648,mat,0,w=.7,bold=.185,tracking=.29,slant=.18)
        for side in (-1,1):
            slash(decals,side*2770,-170,390,mat,0)
    else:
        slash(decals,0,-80,1380,mat,0,w=.31)
        if supply:
            for side in (-1,1):
                for i in range(2):
                    x=-650+i*490
                    stroke(decals,[(side*2440-450,x+275),(side*2440,x),(side*2440+450,x+275)],165,mat,0)
        else:
            for side in (-1,1):
                text(decals,'03',side*2320,-105,520,mat,0,w=.7,bold=.155,slant=.15)
    p,t=decals.arrays()
    pts=p[:,1:3]/MM
    # Project onto the fabric with X forward, Y screen right when seen from above.
    xy=pts[:,[1,0]]*np.array([1 if top else -1,1])
    limit=128 if lod==0 else 211
    # Split long triangles until there is enough curvature detail.
    ready=[]
    todo=list(xy[t])
    while todo:
        tri=todo.pop()
        d=np.linalg.norm(tri-np.roll(tri,-1,0),axis=1)
        k=int(np.argmax(d))
        if d[k]<=limit:
            ready.append(tri)
            continue
        a,b,c=np.roll(tri,-k,0)
        mid=(a+b)*.5
        todo.extend([np.array([a,mid,c]),np.array([mid,b,c])])
    xy=np.concatenate(ready)
    p=sail(xy[:,0],xy[:,1],top,lod)
    t=np.arange(len(p)).reshape((-1,3))[:,::-1]
    # Give the ink the same normal trend as each pressurized chamber.
    dx=cloth(xy[:,0]+4,xy[:,1],top)-cloth(xy[:,0]-4,xy[:,1],top)
    dy=cloth(xy[:,0],xy[:,1]+8,top)-cloth(xy[:,0],xy[:,1]-8,top)
    n=unit(np.cross(dx,dy))*(1 if top else -1)
    m.add(p,t,mat,n,xy)


def canopy(m,supply=False,lod=0):
    bag=GOLD if supply else TEAL
    partner=GOLD_ALT if supply else SKY
    end=NAVY if supply else CORAL
    count=[8,4,2][lod]
    x=XS if lod==0 else XS[[0,2,4,6,8,10,12,14,16]] if lod==1 else XS[[0,4,7,10,13,16]]
    for cell in range(CELLS):
        y=np.linspace(-HALF+SEAM*cell,-HALF+SEAM*(cell+1),count+1)
        columns=np.tile(y,(len(x),1))
        rows=np.tile(x[:,None],(1,len(y)))
        edge=cell in (0,CELLS-1)
        near_edge=cell in (1,CELLS-2)
        stripe=(cell%2==0) ^ (cell>=CELLS//2)
        body=bag.tint(.98 if stripe else 1.045)
        if edge: body=end
        if near_edge: body=partner
        for top in (True,False):
            q=cloth(rows,columns,top)
            # Structural seams go dark at each rib.
            shade=np.ones_like(rows,dtype=float)
            shade[:,0]=shade[:,-1]=.74
            shade[:,1:-1]*=1+.025*np.cos(y[None,1:-1]*.031)
            shade[0]=.86
            shade[-1]*=1.05
            a=[2,1,1][lod]
            b=[12,6,4][lod]
            c=[14,7,5][lod]
            for i,j,material in [
                (0,a,IVORY if edge else NAVY),
                (a,b,body if top else body.tint(.94)),
                (b,c,IVORY if not supply else NAVY),
                (c,len(x)-1,body if edge else partner)]:
                if i==j: continue
                emit_grid(m,q[i:j+1],material,not top,shade=shade[i:j+1])
        # Each forward mouth has a recessed dark baffle, bounded by rib tapes.
        low=cloth(1770,y,False)
        high=cloth(1770,y,True)
        a=low.copy();b=high.copy()
        a[:,0]-=108;b[:,0]-=107
        edgecolor=SHADE if not edge else BIND
        emit_grid(m,np.stack([a,b]),VENT,True,np.stack([a,b])[:,:,1:])
        emit_grid(m,np.stack([a,low]),edgecolor,False,np.stack([a,low])[:,:,:2])
        emit_grid(m,np.stack([b,high]),edgecolor,True,np.stack([b,high])[:,:,:2])
        for col,s in [(0,-1),(-1,1)]:
            p=np.array([a[col],low[col],high[col],b[col]])
            m.add(p,[(0,1,2),(0,2,3)] if s>0 else [(0,2,1),(0,3,2)],BIND)
        tail=np.stack([cloth(-1790,y,False),cloth(-1790,y,True)])
        emit_grid(m,tail,NAVY,False,tail[:,:,1:])
        if lod==0:
            m.pipe(high,12.5,NAVY if not edge else HONEY,6)
            m.pipe(low,9.5,NAVY if not edge else IVORY,5)
            m.pipe(tail[0],13,NAVY,5)
    for i in range(CELLS+1):
        y=-HALF+i*SEAM
        # Fabric end caps and sewn rib tapes.
        if i==0 or i==CELLS:
            p=np.stack([cloth(x,y,False),cloth(x,y,True)],axis=1)
            emit_grid(m,p,NAVY,i==CELLS,p[:,:,[0,2]])
        if lod==0:
            for top in (True,False):
                p=cloth(x,y,top)
                m.pipe(p,9 if top else 12, BIND if i%2 else SHADE,5)
            m.pipe([cloth(1770,y,False),cloth(1770,y,True)],22,NAVY,6)
        elif lod==1:
            m.pipe([cloth(1770,y,False),cloth(1770,y,True)],20,NAVY,4)
        if i in (0,2,4,6,8,10):
            for anchor in (-1000.,1000.):
                endpos=socket(anchor,y/HALF)
                start=cloth(anchor,y,False)
                with m.at(start):
                    m.panel([(-131,5),(132,5),(58,-87),(16,-162),(-16,-162),(-59,-86)],
                            0,26,IVORY if supply else NAVY)
                    if lod==0:
                        m.pipe([(-117,2,-1),(-37,1,-70),(0,0,-151),(36,0,-73),(124,0,-7)],
                               10,TAPE if supply else BIND,5)
                        m.rod((0,-26,-123),(0,25,-123),19,STEEL,8)
                if lod<2:
                    with m.at(endpos,rot=(0,0,90)):
                        m.arc((0,0,0),27,8.5,STEEL,0,360,10,5)
    if lod<2:
        insignia(m,supply,True,lod)
        insignia(m,supply,False,lod)
    # Stabilized end chutes. Small locator tabs on both port and starboard.
    for s in (-1,1):
        world=np.array(plan(0,s))
        with m.at(world,scale=(1,s,1)):
            m.panel([(-1410,-6),(-842,-268),(-415,-299),(363,-240),(1164,22),
                     (744,163),(-516,121)],0,16,end)
            if lod<2:
                m.panel([(-1335,-9),(-834,-234),(-454,-265),(288,-230),(1046,-9),
                         (842,27),(271,-127),(-562,-138)],0,33,NAVY)
                for side in [-1,1]:
                    ey=side*17
                    m.label([(-456,-194),(-391,-259),(295,-225),(375,-186)],
                            ey,IVORY if supply else HONEY,sign=-side)
                m.box((724,0,-78),(147,61,44),BLACK,8 if lod==0 else 0)
                m.box((727,0,-78),(94,66,33),LED if supply else ION)


def build():
    for supply,name in [(False,'canopy'),(True,'supplychute')]:
        for lod in (0,1,2):
            m=Mesh()
            canopy(m,supply,lod)
            m.write(name+('' if not lod else '_lod'+str(lod)),ao=0)
    for x,s in SOCKETS:
        print('socket',socket(x,s)/1000)


if __name__=='__main__':
    build()
