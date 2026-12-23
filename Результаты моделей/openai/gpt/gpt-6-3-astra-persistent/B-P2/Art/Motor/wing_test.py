"""Offline flight controls, folded and extended gear, sight and wreck checks."""
from wing_foils import *
from sight_test import ray
from functools import cache

@cache
def verts(name):
    data=(DEST/('Mot'+name+'.bwm')).read_bytes()
    sig,n,nt=struct.unpack_from('<4sII',data)
    assert sig==b'BWM1'
    return np.frombuffer(data,dtype=DTYPE,offset=12,count=n)['p'].astype(float)

def baked(parts):
    return [(tag,verts(tag)@np.asarray(r)+p)for tag,p,r,_ in parts]

def taxi():
    contacts=0
    for low in (False,True):
        for i in range(63):
            items=pose(turn=sin(i*.331),gear=1.,low=low,power=.5*(1.+cos(i*.18)),
                       travel=17.33*(i-31),rotor=.117*i,damaged=i%2==1)[-1]
            for tag,p in baked(items):
                lowpoint=p[:,2].min()
                assert lowpoint>=-.05,(tag,lowpoint)
                if tag in ('WingFront','WingMain','WingNoseLow','WingGearLLow','WingGearRLow'):
                    assert lowpoint<.39,(tag,lowpoint)
                    contacts+=1
                elif 'Prop' in tag or 'Blur' in tag:
                    assert lowpoint>24.7,(tag,lowpoint)
                else:assert lowpoint>13.4,(tag,lowpoint)
    assert contacts==378
    print('126 planted poses across signed travel, steering and both LODs, all 378 tire contacts verified.')

def folding():
    # The upper surface must enclose each folded trunnion and brake pack.
    clearance=999.
    for low in (False,True):
        for i in range(17):
            items=pose(turn=sin(.32*i),gear=.0,travel=9.12*i,low=low)[-1]
            for tag,p in baked(items):
                if 'Nose' in tag or 'Front' in tag:
                    assert np.abs(p[:,1]).max()<16.
                    assert p[:,2].min()>107. and p[:,2].max()<160.
                if 'Gear' not in tag and 'Main' not in tag:continue
                for x,y,z in p:
                    q=rot(V(x,abs(y)-61.,z-124.),X,-4.)
                    delta=at_x(MAIN,q.y,x,1.).z-q.z
                    if delta<clearance:clearance=delta
        for i in range(31):
            items=pose(gear=i/30.,low=low,travel=i*9.41,turn=sin(.29*i))[-1]
            for tag,p in baked(items):
                assert p[:,2].min()>=-.05,(tag,i,p[:,2].min())
    assert clearance>1.3,clearance
    print('Folded main gear maximum height',round(clearance,2),'cm below the upper skin. Both nose and main gear tested.')

def clear():
    count=0;glints=0
    directions=[(y,z)for y in (-8.,-4.,-2.,.0,2.,4.,8.) for z in (-5.,-4.,-2.,.0,2.,4.,8.)]
    for i in range(36):
        for optic in (False,True):
            data=pose(turn=sin(.16*i),lift=cos(.29*i),gear=.5+.5*cos(.133*i),power=.94,
                      throttle=i/35.,inside=not optic,rotor=i*.039,damaged=i%3==0,
                      bank=112.*sin(.26*i),pitch=71.*cos(.37*i),altitude=673.*i)
            for y,z in directions:
                t,name=ray(data,optic,y,z);count+=1
                if name=='WingSpin' and (y or z):
                    glints+=1
                else:assert not name,(optic,y,z,name,t)
            # Fixed forward fire lines for both cannon and both outboard pods.
            for s in S:
                for pt in (CANNON,POD):
                    q=mirror(pt,s)
                    fire=(q,q,q,*data[3:])
                    t,name=ray(fire);count+=1
                    assert not name,(i,pt,s,name,t)
    print(count,'sight and stores rays. No central obstructions,',glints,'peripheral tip-glints.')

def wreck():
    for tag in ('WingWreck','WingWreckLow'):
        p=verts(tag)
        assert p[:,2].min()>-.51
        assert p[:,2].max()<266.
        ground=p[p[:,2]<1.4]
        for x,y in ((357.,.0),(-102.,-329.),(137.,349.),(-16.,.0),(-156.,-551.)):
            contact=ground[(np.abs(ground[:,0]-x)<98.)&(np.abs(ground[:,1]-y)<46.)]
            assert len(contact)>1,(tag,x,y,len(contact))
        print(tag,'bounds',p.min(axis=0).round(2),p.max(axis=0).round(2))
    assert np.all(np.abs(verts('WingTip'))<np.asarray((102.,115.,36.)))

if __name__=='__main__':
    taxi();folding();clear();wreck()
