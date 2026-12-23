"""Path, headroom, support, terrain footprint, dependency and import QA."""
from mira import *
from check import measure
from PIL import Image
from scipy import ndimage as nd

def line(a,b,step=12):
    return np.linspace(a,b,max(2,1+ceil(np.linalg.norm(v(a)-v(b))/step)))
def blocked(g,points,radius,height,strict=False,step=.01):
    points=v(points)
    result=np.zeros(len(points),bool)
    low=points[:,2].min();high=points[:,2].max()+height
    for name,p in g.parts.items():
        for center,half,yaw,rise in p.boxes:
            extent=half[2]+abs(rise)*half[0]
            if center[2]+extent<low+step or center[2]-extent>=high:continue
            q=(points-center)@rot(0,0,yaw)
            z=q[:,2]-np.clip(q[:,0],-half[0],half[0])*rise
            gap=np.linalg.norm(np.maximum(0,np.abs(q[:,:2])-half[:2]),axis=1)
            overlap=(gap<radius)&(z<half[2]-step)&(z+height>-half[2]+.01)
            if strict and overlap.any():
                raise AssertionError((name,points[overlap][:6],gap[overlap][:6],center,half,yaw,rise))
            result|=overlap
    return result
def supported(g,points):
    points=v(points);result=np.zeros(len(points),bool)
    for p in g.parts.values():
        if p.section!='Deck':continue
        for center,half,yaw,rise in p.boxes:
            q=(points-center)@rot(0,0,yaw)
            z=q[:,2]-np.clip(q[:,0],-half[0],half[0])*rise
            inside=np.all(np.abs(q[:,:2])<=half[:2]+.1,axis=1)
            result|=inside&(np.abs(z-half[2])<5.1)
    return result

def reachable(g,z,anchors,external=True):
    # Clip each footprint to a small sub-grid before testing the rounded player
    # capsule. No path may escape to the beach to join two interior rooms.
    radius,height=36.,182.
    lowX,lowY=-3795,-2865
    step=15
    xm=np.arange(lowX,3796,step);ym=np.arange(lowY,2866,step)
    allow=np.zeros((len(ym),len(xm)),bool)
    reject=np.zeros_like(allow)
    def stamp(center,half,yaw,rise,floor):
        extent=half[2]+abs(rise)*half[0]
        if center[2]+extent+5.1<z or center[2]-extent>=z+height:return
        m=rot(0,0,yaw)
        dx,dy,_=np.abs(m)@half
        dx+=radius;dy+=radius
        xx=slice(*np.searchsorted(xm,[center[0]-dx,center[0]+dx+1]))
        yy=slice(*np.searchsorted(ym,[center[1]-dy,center[1]+dy+1]))
        x,y=np.meshgrid(xm[xx],ym[yy])
        q=(xyz(x,y,z)-center)@m
        zz=q[:,:,2]-np.clip(q[:,:,0],-half[0],half[0])*rise
        inside=(zz<half[2]-4.1)&(zz+height>-half[2]+.1)
        gap=np.maximum(0,np.abs(q[:,:,:2])-half[:2])
        reject[yy,xx]|=inside&(np.sum(np.square(gap),axis=2)<radius*radius)
        if floor:
            allow[yy,xx]|=np.all(np.abs(q[:,:,:2])<=half[:2]+.1,axis=2)&(abs(zz-half[2])<5.1)
    for p in g.parts.values():
        for item in p.boxes:stamp(*item,p.section=='Deck')
    if external:
        for name,center,yaw in g.props:
            half=dims(name)
            stamp(v(center)+Z*half[2],half,yaw,0,False)
        for q in g.trees:stamp(v(q)+Z*400,v([48,48,400]),0,0,False)
    region,count=nd.label(allow&~reject)
    def zone(p):return region[round((p[1]-lowY)/step),round((p[0]-lowX)/step)]
    main=zone(anchors[0])
    assert main>0,(z,anchors[0],main)
    dry=zone((-2600,0)) if z==0 else main
    assert dry>0
    for p in anchors:
        basin=z==0 and -3241<p[0]<-1959 and abs(p[1])<1161
        assert zone(p)==(dry if basin else main),(z,p,zone(p),main,dry)
    biggest=sorted(np.bincount(region.ravel())[1:]*.0225,reverse=True)
    total=1+(main!=dry)
    print('Connected floor z=%d area %.1f sq m, isolated %.1f m²'%(z,sum(biggest[:total]),sum(biggest[total:])))
    assert sum(biggest[total:])<5,(z,biggest[:10])

def dims(name):
    for line in (ART.parent/'Props'/'KitBounds.csv').read_text().splitlines()[1:]:
        data=line.split(',')
        if data[0]==name:
            numbers=np.asarray(data[4:],float)
            return (numbers[3:]-numbers[:3])*.5
    raise KeyError(name)
def clearance(g):
    assert len(g.doors)>=4 and len(g.stairs)>=10 and len(g.rooms)==35
    anchors={z:[(0,0)] for z in ZONES}
    anchors[COURT]=[(-1770,0)]
    for center,yaw in g.doors:
        delta=rot(0,0,yaw)@X
        anchors[0].append(v(center)-delta*103)
        blocked(g,line(v(center)-delta*123,v(center)+delta*(18 if yaw==180 else 121)),36,182,True,3)
    for j,(a,b,w) in enumerate(g.stairs):
        e=unit((v(b)-v(a))*[1,1,0])
        assert w>145 and b[2]>a[2]
        for offset in (-34.,0.,34.):
            centers=line(a,b,5)+np.cross(Z,e)*offset
            blocked(g,centers,36,182,True,23)
            assert supported(g,centers).all(),(j,centers[~supported(g,centers)])
        before=v(a)-e*89;after=v(b)+e*92
        blocked(g,line(before,a),36,182,True,4)
        blocked(g,line(b,after),36,182,True,4)
        if a[2] in anchors:anchors[a[2]].append(before)
        if b[2] in anchors:anchors[b[2]].append(after)
    drive=np.concatenate([line((x,-1420,0),(x,1420,0),6) for x in range(2020,3001,15)])
    blocked(g,drive,3,390,True,2)
    for y in (-40,0,40):blocked(g,line((-1286,y,0),(1800,y,0)),36,182,True)
    points=[]
    for no,c,d,b in g.rooms:
        for pt in (c,d,b):anchors[pt[2]].append(pt)
        points.append(line((0,d[1],d[2]),b,19))
    blocked(g,np.concatenate(points),36,182,True)
    for p in g.loot:
        if p[2] in anchors:anchors[p[2]].append(p)
    if g.loot:
        blocked(g,g.loot,47,105,True)
        assert supported(g,v(g.loot)).all()
    for name,pos,yaw in g.props:
        half=dims(name)
        points=v(pos)+xyz(*np.meshgrid([-half[0],0,half[0]],[-half[1],0,half[1]],[0]))@rot(0,0,yaw).T
        points=points.reshape(-1,3)
        blocked(g,points,5,half[2]*2,True,4)
        assert supported(g,points).all(),(name,pos)
    for z,pts in anchors.items():reachable(g,z,pts)
    print('All four doors, %d flights, all 35 bedroom and balcony routes and %d loot sites clear.'%(len(g.stairs),len(g.loot)))
def graph(g):
    # Every linked piece belongs to a directed acyclic support graph.
    assert len(g.links)==len(set(g.links))
    for parent,child in g.links:assert parent in g.parts and child in g.parts
    for k in g.parts:
        pending=[j for i,j in g.links if i==k]
        while pending:
            q=pending.pop()
            assert q!=k
            pending.extend(j for i,j in g.links if i==q)
    for name,p,r,warm in g.lights:assert name in g.parts and r>0
    assert all(1<=len(p.boxes)<=10 for p in g.parts.values())
def verify(g):
    with Image.open(OUT/'Hotel.png') as im:
        assert im.size==(4096,4096)
        im.verify()
    actual=set(p.stem for p in OUT.glob('Hotel*.bwm'))
    expected=set(g.parts)|{'HotelLow'}
    assert actual==expected,(actual-expected,expected-actual)
    graph(g)
    clearance(g)
    rows=['Mesh,Section,Material,Boxes,LOD0,LOD1,LOD2,Xmin,Ymin,Zmin,Xmax,Ymax,Zmax']
    mins=[];maxs=[];tris=[];count=0
    for key,p in g.parts.items():
        count+=len(p.boxes)
        a,x0,x1=measure(OUT/(key+'.bwm'))
        b,y0,y1=measure(LOD/(key+'_1.bwm'))
        c,z0,z1=measure(LOD/(key+'_2.bwm'))
        assert a>=b>=c,(key,a,b,c)
        mins.append(x0);maxs.append(x1);tris.append((a,b,c))
        values=np.r_[x0,x1]
        rows.append(','.join([key,p.section,p.material,str(len(p.boxes)),str(a),str(b),str(c),*('%.2f'%e for e in values)]))
    low=np.min(mins,axis=0);high=np.max(maxs,axis=0)
    assert low[0]>=-3800 and high[0]<=3800 and low[1]>=-2880 and high[1]<=2880,(low,high)
    assert low[2]>=-90 and high[2]<2600
    assert len(g.parts)<=215 and np.all(np.sum(tris,axis=0)<=[180000,38000,15000])
    print(g.name,len(g.parts),'pieces',count,'boxes',np.sum(tris,axis=0),'triangles')
    print('Bounds',low.round(2),high.round(2),'dimensions',(high-low).round(2))
    t,a,b=measure(OUT/'HotelLow.bwm')
    assert 500<t<6500
    print('Proxy',t,'triangles')
    (ART/'HotelBounds.csv').write_text('\n'.join(rows)+'\n')


def shell_drive(paths):
    """Clip the actual exported triangles, including plates, lamps and ribs,
    against the drive corridor with a 2 cm tolerance for ground markings."""
    low=v([2020,-1400,2.1]);high=v([3000,1400,390])
    def clip(q,i,s,t):
        out=[]
        a=q[-1];delta=(a[i]-t)*s
        for b in q:
            ds=(b[i]-t)*s
            if (delta<0)!=(ds<0):out.append(a+(b-a)*delta/(delta-ds))
            if ds>=0:out.append(b)
            a=b;delta=ds
        return out
    for p in paths:
        verts,tri=load(p)
        pts=verts['pos'][tri]
        mask=np.all(pts.max(1)>=low,axis=1)&np.all(pts.min(1)<=high,axis=1)
        for q in pts[mask]:
            for i in range(3):
                if not len(q):break
                q=clip(q,i,1,low[i])
                if len(q):q=clip(q,i,-1,high[i])
            assert not len(q),(p,q)

if __name__=='__main__':
    verify(build(2))
    shell_drive(list(OUT.glob('Hotel*.bwm'))+list(LOD.glob('Hotel*.bwm')))
    print('All columns, trims and concrete surfaces clear the vehicle corridor.')
