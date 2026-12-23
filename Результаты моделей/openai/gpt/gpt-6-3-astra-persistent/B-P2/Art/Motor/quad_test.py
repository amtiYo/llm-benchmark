"""Production geometry and seated sightline tests for the Tramontana Q7."""
from quad_core import *
from quad_sight import run,tester
def survey():
    for key,options in [('near',{}),('driving',dict(inside=True)),('distant',dict(low=True)),('soldier',dict(rider=True))]:
        _,_,items,_=pose(**options)
        print('%s, %d draw parts, %d triangles'%(key,len(items),sum(len(load(name)[1])for name,*_ in items)))
    for n in ('','Hit','Low','Tire','TireLow','Wreck','WreckLow','Debris'):
        a,i=load('MotQuad'+n)
        p=a['p'].astype('d')
        if n.startswith('Tire'):
            r=np.max(np.linalg.norm(p[:,[0,2]],axis=1))
            assert abs(r-34.)<.17
        elif n.startswith('Wreck'):
            assert .0<=np.min(p[:,2])<.3
            assert np.max(p[:,2])<127.
        elif n=='Debris':
            assert np.all(np.abs(p)<[35.,19.,35.])
        else:
            assert np.max(p[:,0])>112. and np.min(p[:,0])< -109.
            assert np.max(np.abs(p[:,1]))<69. and np.max(p[:,2])<135.
        if n in ('Debris','Wreck','WreckLow'):assert not a['m'][:,2].any()
def gauges():
    # Project actual drum placement relative to the rider's eyes. Test both
    # covers and the full handlebar assembly in their own local spaces.
    body,proc=tester(path_for('MotQuad'))
    bar,handle=tester(path_for('MotQuadBars'))
    shoes={n:load('MotQuadBoot'+n)[0]for n in ('L','R')}
    count=0;worst=.0
    for rise,drop in ((.0,.0),(.0,1.),(.41,.21),(.5,1.),(1.,.0),(1.,1.)):
        for t in np.linspace(-1.,1.,11):
            eye,_,items,_=pose(steer=t,stand=rise,landing=drop,inside=True,speed=2970.,throttle=.73)
            eye=np.asarray(eye)
            where=np.asarray(CLUSTER)
            frame=np.asarray([rot(v,Y,PANEL)for v in AX])
            probes=np.asarray([[.12,j*3.22+x,.84+z]for j in (-1,0,1)for x in (-1.1,.0,1.1)for z in (-1.81,.0,1.81)])
            p=where+probes@frame
            assert not body(eye,p,'sight').any(),(rise,drop,t)
            _,h,r,k,_=items[1]
            rr=np.asarray(r).T
            assert not bar((eye-h)@rr,(p-h)@rr,'sight').any(),(rise,drop,t)
            count+=len(p)
            for name,p,r,k,_ in items[16:]:
                if not 'Boot'in name:continue
                a=shoes[name[-1]].copy()
                transform(a,p,r,k)
                world=a['p'].astype('d')
                foot=world[world[:,2]<35.]
                assert len(foot)>0
                assert np.max(np.abs(foot[:,0]))<19. and np.max(np.abs(foot[:,1]))<51.
                worst=max(worst,abs(foot[:,2].min()-34.))
    for stream in (proc,handle):stream.stdin.close();stream.wait()
    print(f'{count} speed readout rays, unobstructed. Maximum first-person sole offset {worst:.2f} cm.')
    assert worst<1.
if __name__=='__main__':
    survey();gauges();run()

