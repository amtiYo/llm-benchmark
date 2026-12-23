"""Measure optical and mechanical clearances on the assembled Lucerna 13."""
from jet_core import *
import sight_test as query
query.DEST=DEST

def probes(p,d,items,near=.056):
    best=(np.inf,'')
    p=np.asarray(p);d=np.asarray(d)
    for name,q,basis,atlas in items:
        r=np.asarray(basis)
        t=query.hit(name,r@(p-q),r@d,near)
        if t<best[0]:best=t,name
    return best
def cabinocclusion():
    for yaw in range(-28,31):
        print('%3d'%yaw,end=' ')
        for pitch in range(-8,12):
            cam,opt,gun,cols,items,aux,auto=pose(yaw,pitch)
            q,name=probes(cam,cols[0],items)
            print('.' if not name else '#' if name=='Jet' else 'G',end='')
        print()
def testoptics():
    bad=[];count=0
    for yaw in (-124.,-120.,-111.,-97.,-75.,-33.,-10.,-.5,.0,8.,37.,74.,96.,112.,119.,124.):
        for i,pitch in enumerate([-12.+k*3.25 for k in range(21)]):
            for low in (True,False):
                cam,opt,gun,cols,items,aux,auto=pose(yaw,pitch,fire=i%2,low=low,damaged=i%3==0)
                axes=np.asarray(cols,dtype='d')
                for u,v in ((0.,0.),(2.,0.),(-2.,0.),(0.,2.),(0.,-2.)):
                    direction=axes[0]+tan(radians(u))*axes[1]+tan(radians(v))*axes[2]
                    q,name=probes(opt,direction,items)
                    count+=1
                    if name:bad.append(('optic',yaw,pitch,u,v,low,name,round(q,2)))
                for where,src in (('gun',gun),('coax',aux)):
                    q,name=probes(src,cols[0],items,near=.3)
                    count+=1
                    if name:bad.append((where,yaw,pitch,low,name,round(q,2)))
    print('Lucerna optic, primary and auxiliary rays',count,'obscured',len(bad))
    for k in bad[:12]:print(*k)
    return len(bad)

def read(name):
    data=(DEST/('MotJet'+name+'.bwm')).read_bytes()
    sig,n,nt=struct.unpack_from('<4sII',data)
    assert sig==b'BWM1'
    return np.ndarray(shape=(n,),buffer=data,dtype=DTYPE,offset=12)
def clearbridge():
    if STAGE:
        import shutil
        for name,p,r,atlas in pose(inside=True)[4]:
            if atlas=='Arm':
                path=PRODUCTION/('Mot'+name+'.bwm')
                if not (WORK/path.name).exists():shutil.copyfile(path,WORK/path.name)
    bad=[];count=0
    for k in range(47):
        yaw=.5*k-8.5
        for pitch in (-1.3,-1.,-.51,.0,1.3,4.,6.,7.):
            cam,opt,gun,cols,items,aux,auto=pose(yaw,pitch,steer=sin(k*.31),throttle=cos(k*.45),
                                                 inside=True,damaged=k%2,course=k*8.)
            assert not auto
            for u,v in ((.0,.0),(-.49,.0),(.49,.0),(.0,-.49),(.0,.49)):
                d=cols[0]+cols[1]*tan(radians(u))+cols[2]*tan(radians(v))
                q,name=probes(cam,d,items)
                count+=1
                if name:bad.append(('pilot',yaw,pitch,u,v,name,round(q,2)))
    print('Lucerna bridge rays',count,'obscured',len(bad))
    for k in bad[:13]:print(*k)
    return len(bad)
def motion():
    mast=read('')['p'].astype('d')-RADAR
    near=mast[(mast[:,2]>-16.)&(mast[:,2]<11.)]
    radar=read('Radar')['p'].astype('d')
    d=np.linalg.norm(near[:,:2],axis=1).min()-np.linalg.norm(radar[:,:2],axis=1).max()
    assert d>9.,d
    hood=read('Hood')['p'].astype('d')
    min_d=1.e7
    measured=0
    for turn in np.linspace(-1.,1.,21):
        for shift in np.linspace(-1.,.0,13):
            state=pose(steer=turn,throttle=shift)
            for name,p,r,atlas in state[4]:
                if name!='JetHood':continue
                q=hood@np.asarray(r)+p
                # Bound the inner ladder posts by y ±22.1 and the transom by
                # x -598. The underside of the step remains over z 71.5.
                inside=np.abs(q[:,1]).min()-22.1
                gap=-598.-q[:,0].max()
                openz=71.5-q[:,2].max()
                exhaust=np.linalg.norm((q-(-603.,150.*np.sign(p.y),37.)),axis=1).min()-21.
                assert min(inside,gap,openz,exhaust)>1.,(turn,shift,inside,gap,openz,exhaust)
                min_d=min(min_d,inside,gap,openz,exhaust)
                measured+=1
    print('%d jet bucket sweeps, %.2f cm minimum standoff, %.2f cm scanner clearance'%(measured,min_d,d))
    gap=1.e7
    for yaw in range(-124,125,2):
        cam,opt,gun,cols,items,aux,auto=pose(yaw,-12.)
        for x in range(92,233,7):
            p=gun-cols[0]*(232.-x)
            q=query.hit('Jet',np.asarray(p),np.array([.0,.0,-1.]),near=.01)
            gap=min(gap,q-9.)
    print('Barrel to foredeck at full depression, %.2f cm minimum clearance'%gap)
    assert gap>9.,gap
def wreck():
    frag=read('Debris')
    assert np.all(np.abs(frag['p'])<=(28.,94.,31.))
    for name in ('Wreck','WreckLow','List','ListLow','Debris'):
        hull=read(name)
        assert not hull['m'][:,2].any()
        if name=='Debris':continue
        assert hull['p'][:,0].min()<-588. and hull['p'][:,0].max()>584.
        assert hull['p'][:,2].min()<-46. and hull['p'][:,2].max()>218.
    print('Wreck bounds and detached scanner verified.')
if __name__=='__main__':
    if '--survey' in sys.argv:cabinocclusion()
    tests=[a for a in sys.argv[1:]if a!='--temp']
    if not tests or '--motion' in tests:motion()
    if not tests or '--optics' in tests:assert not testoptics()
    if not tests or '--bridge' in tests:assert not clearbridge()
    if not tests or '--wreck' in tests:wreck()
