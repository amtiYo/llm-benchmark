"""Model and movement tests of every business on both Casa ground floor depths."""
from assembly import *
from check import measure
from PIL import Image
from scipy import ndimage as nd
import argparse

def path(a,b,step=5.):
    n=max(1,int(math.ceil(np.linalg.norm(v(a)-v(b))/step)))
    return np.linspace(a,b,n+1)
def blocked(g,p,r=36,h=182,strict=False):
    points=v(p)
    overlap=np.zeros(len(points),bool)
    for k,L in g.parts.items():
        for center,half,yaw,rise in L.boxes:
            a=(points-center)@rot(0,0,yaw)
            z=a[:,2]-np.clip(a[:,0],-half[0],half[0])*rise
            gap=np.linalg.norm(np.maximum(0.,np.abs(a[:,:2])-half[:2]),axis=1)
            bad=(gap<r-.001)&(z<half[2]-.1)&(z+h>-half[2]+.1)
            if strict and np.any(bad):
                raise AssertionError((k,center,half,yaw,points[bad][:3],gap[bad][:3]))
            overlap|=bad
    return overlap
def routes(g):
    # Both D=2 and D=3 have these horizontal lanes in common. A full-size
    # standing body passes through the front, then either way across the shop.
    trails=[]
    for y in [-196.,-170.,-144.]:
        trails.append(path((208.,y,0),(-309.,y,0)))
    for x in [-322.,-308.,-294.]:trails.append(path((x,-524.,0),(x,524.,0)))
    for y in [-510.,510.]:
        for d in [-18.,0.,18.]:
            trails.append(path((-308.,y+d,0),(-702.,y+d,0)))
    # D=2. The stair is 150 cm wide, starts at y=-238 and has a conservative
    # 90 cm run-in. The rear exit is at y=510, centred on x=-680.
    trails.append(path((-517.,-510.,0),(-517.,-238.,0)))
    trails.append(path((-307.,-344.,0),(-517.,-344.,0)))
    blocked(g,np.concatenate(trails),strict=True)
    blocked(g,g.loot,43,122,strict=True)
    # A side window is at x=-170 on the -Y end, and x=-510 at both ends of a
    # two-bay home. A three-bay home has its rear side windows further back.
    for sign,x in [(-1.,-170.),(-1.,-510.),(1.,-510.)]:
        q=np.concatenate([path((x-72,sign*y,91.),(x+72,sign*y,91.)) for y in np.arange(552.,668.,5.)])
        blocked(g,q,3.,139.,True)
    # Numerical connectivity includes crate positions, stair landing and both
    # ends of the aisle. A 6 cm grid catches islands formed by angled props.
    x,y=np.meshgrid(np.arange(-630,217,6),np.arange(-630,631,6))
    p=xyz(x,y,0.).reshape(-1,3)
    walk=(~blocked(g,p)).reshape(x.shape)
    stair=(np.abs(x+517)<111)&(np.abs(y)<274)
    for d in [2,3]:
        region,_=nd.label(walk&(~stair if d==2 else True))
        def zone(a,b,*z):return region[int(round((b+630)/6)),int(round((a+630)/6))]
        main=zone(-302.,-170.)
        assert main>0
        for a,b,*z in [*g.loot,(107.,-170.),(-609.,510.),(-609.,-510.),(-517.,-358.)]:
            assert zone(a,b)==main,(g.key,d,a,b,zone(a,b),main)
    assert len(set(g.loot))==3,g.name
def links(g):
    assert len(g.links)==len(set(g.links))
    assert 15<=len(g.parts)<=24
    assert len([p for p in g.parts.values() if p.section=='Wall'])==4
    for parent,child in g.links:assert parent in g.parts and child in g.parts
    for k,p in g.parts.items():
        if p.material=='Glass':
            assert p.section=='Pane' and any(b==k for a,b in g.links)
        assert 1<=len(p.boxes)<=10
        nodes=[b for a,b in g.links if a==k]
        while nodes:
            u=nodes.pop()
            assert u!=k
            nodes.extend(b for a,b in g.links if a==u)
    assert g.power in g.parts
    for name,p,r,warm in g.lights:assert name in g.parts and 0<r<700
def assets(g,game):
    rows=[];tri=[];mins=[];maxs=[]
    base=OUT if game else ART/'proof'
    lod=LOD if game else ART/'proof'
    for k,p in g.parts.items():
        a,low,high=measure(base/(k+'.bwm'))
        b,_,_=measure(lod/(k+'_1.bwm'))
        c,_,_=measure(lod/(k+'_2.bwm'))
        assert a>=b>=c,(k,a,b,c)
        if p.section=='Wall':assert low[2]>=-.1 and high[2]<=315.1,(k,low,high)
        assert low[0]>=-585 and high[0]<=190.,(k,low,high)
        assert low[1]>=-681. and high[1]<=681.,(k,low,high)
        assert high[2]<=315.,(k,low,high)
        if low[0]<-24. and p.section!='Wall':
            assert low[1]>=-657. and high[1]<=657.,(k,low,high)
        if low[2]<-6.:assert low[0]>=14. and high[0]<=114.,(k,low,high)
        mins.append(low);maxs.append(high)
        tri.append((a,b,c))
        row=[k,p.section,p.material,len(p.boxes),a,b,c]+['%.2f'%e for e in np.r_[low,high]]
        rows.append(','.join(map(str,row)))
    near,mid,far=np.sum(tri,axis=0)
    t,x,y=measure(base/(g.proxy+'.bwm'))
    assert t<=1800
    low=np.min(mins,axis=0);high=np.max(maxs,axis=0)
    counts=[len(g.parts),sum(len(p.boxes) for p in g.parts.values()),len(g.lights)]
    print('%s parts %d boxes %d lights %d'%tuple([g.key]+counts),'triangles',near,mid,far,'proxy',t,'bounds',low.round(1),high.round(1))
    return rows

def verify(args):
    groups=[build(trade,2) for trade in SHOPS if not args.keys or trade.key in args.keys]
    assert groups
    table=['Model,Section,Material,Boxes,Near,Mid,Far,Xmin,Ymin,Zmin,Xmax,Ymax,Zmax']
    errors=[]
    for g in groups:
        try:links(g);routes(g)
        except AssertionError as e:errors.append(str(e));print('layout',g.key,e)
        if not args.layout:
            try:table.extend(assets(g,args.game))
            except AssertionError as e:errors.append(str(e));print('mesh',g.key,e)
    assert not errors,errors
    if not args.keys and not args.layout:
        base=OUT if args.game else ART/'proof'
        names={k for g in groups for k in g.parts}|set(g.proxy for g in groups)
        found=set(f.stem for f in base.glob('Street*.bwm') if '_' not in f.stem)
        assert names==found,(found-names,names-found)
        with Image.open(OUT/'Street.png' if args.game else ART/'proof.png') as im:
            assert im.size==(4096,4096)
            for k,(x,y,w,h) in BLUEPRINT.items():
                patch=np.asarray(im.crop((x,y,x+w,y+h)))
                if k=='white':assert np.min(patch)==255
                else:assert patch.std((0,1)).max()>5.7,k
        if args.game:(ART/'StreetBounds.csv').write_text('\n'.join(table)+'\n')
        print(len(table)-1,'pieces with three levels and six proxies')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('keys',nargs='*')
    parser.add_argument('--game',action='store_true')
    parser.add_argument('--layout',action='store_true')
    verify(parser.parse_args())
