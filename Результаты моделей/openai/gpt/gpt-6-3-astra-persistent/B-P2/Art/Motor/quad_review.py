"""Offline cameras and body-fit inspection using the exact game transforms."""
from quad_core import *
import look,shutil
if STAGE:
    for label in ('Arm','Man','MotQuad'):
        if not (WORK/(label+'.png')).exists():shutil.copyfile(PRODUCTION/(label+'.png'),WORK/(label+'.png'))
    look.DEST=DEST

def ground():
    path=WORK/'quad_terrace.bwm'
    if path.exists():return path
    m=begin('Terrace')
    for a in range(-5,6):
        for b in range(-5,6):
            panel((a*723.,b*723.,-.51),X*723.,Y*723.,paint('9c907b',.89,.01,.0,.98,'qpaint'),Z)
    m.save(path)
    return path

def scene(tag,eye=None,target=None,fov=47,items=None,floor=True,keep=None,
          size=(1224,717),sun=(2.51,2.38,2.17),day=(.59,.67,.82),exposure=1.,
          dir=(.69,.75,.88),samples=2,down=.0,pan=.0,**options):
    cam,cols,parts,man=pose(**options)
    if eye is None:eye=cam
    if target is None:target=eye+rot(rot(cols[0],Y,down),Z,pan)*130.
    if items is None:items=parts
    paths=[]
    objects=[]
    try:
        for i,item in enumerate(items):
            if isinstance(item,str):item=('MotQuad'+item,O,AX,(1.,1.,1.),'MotQuad')
            name,pos,r,k,atlas=item
            if keep is not None and not keep(name):continue
            if atlas!='Man' and np.allclose(r,AX)and np.allclose(k,(1.,1.,1.)):path=path_for(name)
            else:
                path=WORK/('quad_view%d.bwm'%i)
                a,idx=load(name)
                transform(a,O,r,k)
                # The infantry exporter writes the other winding. Mirror the
                # engine loader's per-face correction in the offline preview.
                if atlas=='Man':
                    v=a['p'][idx].astype('d')
                    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
                    rev=np.sum(n*a['n'][idx].mean(axis=1),axis=1)>0.
                    idx[rev]=idx[rev,::-1]
                with open(path,'wb')as f:
                    f.write(struct.pack('<4sII',b'BWM1',len(a),idx.size));f.write(a.tobytes());f.write(idx.tobytes())
                paths.append(path)
            objects.append((path,V(pos),atlas if atlas!='MotQuad' else None))
        if floor:objects.append((ground(),O))
        return look.view('quad'+tag,objects,eye,target,fov,size=size,samples=samples,atlas='MotQuad',
             dir=dir,sun=sun,bg=(.52,.68,.86),sky=day,exposure=exposure)
    finally:
        for p in paths:p.unlink(missing_ok=True)
def standalone(k):
    if k=='tire':scene(k,(88.,112.,36.),(0.,0.,1.1),39.,items=['Tire'],floor=False)
    if k=='bare':
        scene(k,(266.,213.,113.),(.0,.0,31.),48.,keep=lambda n:n in ('MotQuadTire','MotQuadLink','MotQuadShock'))
    if k=='strut':
        scene(k,(131.,3.,41.),(69.,39.,49.),50.,keep=lambda n:n in ('MotQuadTire','MotQuadLink','MotQuadShock'),steer=-.74,wheels=(-11.,9.,.0,.0))
def inspect(k):
    if k=='front':scene(k,(264.,227.,151.),(-3.,.0,55.),54.,steer=.23)
    if k=='rear':scene(k,(-265.,-219.,164.),(-9.,.0,55.),54.,dir=(-.66,-.71,.89))
    if k=='side':scene(k,(-13.,-319.,98.),(.0,.0,65.),51.,dir=(.66,-.74,.81))
    if k=='cargo':scene(k,(-212.,143.,172.),(-61.,.0,91.),42.,dir=(-.61,.71,.87))
    if k=='engine':scene(k,(21.,162.,57.),(-11.,.0,53.),41.)
    if k=='winch':scene(k,(244.,89.,48.),(66.,.0,63.),46.,steer=-.67)
    if k=='suspension':scene(k,(174.,11.,32.),(65.,.0,54.),61.,wheels=(9.,-7.,.0,.0))
    if k=='top':scene(k,(127.,94.,336.),(.0,.0,61.),54.)
    if k=='low':scene(k,(264.,227.,151.),(-3.,.0,55.),54.,steer=.23,low=True,size=(907,544))
    if k=='damage':scene(k,(264.,227.,151.),(-3.,.0,55.),54.,steer=-.51,damage=True)
    if k=='wreck':scene(k,(257.,211.,141.),(-6.,.0,42.),54.,items=['Wreck'])
    if k=='wreckback':scene(k,(-268.,-183.,119.),(-6.,.0,48.),54.,items=['Wreck'],dir=(-.64,-.71,.83))
    if k=='wrecklow':scene(k,(257.,211.,141.),(-6.,.0,42.),54.,items=['WreckLow'],size=(907,544))
    if k=='fragment':scene(k,(58.,103.,45.),(.0,.0,.0),64.,items=['Debris'],floor=False)
    if k=='pilot':scene(k,(278.,269.,146.),(-4.,.0,81.),55.,rider=True,steer=.37,speed=1704.,throttle=.63)
    if k=='lock':scene(k,(218.,-262.,139.),(-3.,.0,91.),54.,rider=True,steer=-1.,speed=515.,throttle=.18,dir=(.71,-.79,.66))
    if k=='fit':scene(k,(27.,348.,124.),(.0,.0,91.),53.,rider=True)
    if k=='jump':
        scene(k,(276.,164.,56.),(3.,.0,81.),64.,rider=True,stand=1.,wheels=(-11.,-11.,-11.,-11.),
              speed=2331.,throttle=.96,steer=.35,floor=False,gear=1)
    if k=='bank':
        scene(k,(-213.,219.,178.),(6.,.0,91.),61.,rider=True,wheels=(9.,-8.,6.,-11.),steer=1.,speed=1967.,throttle=.78,dir=(-.67,.61,.92),gear=2)
    if k=='clasp':scene(k,(121.,149.,161.),(27.,22.,126.),37.,rider=True,steer=.89,speed=1591.,throttle=.77)
    def helmet(fov=94.,**kw):
        scene(k,inside=True,fov=fov,size=(1264,711),day=(.57,.66,.82),
              exposure=1.08,sun=(2.39,2.31,2.18),dir=(-.37,-.73,.88),**kw)
    if k=='ride':helmet(speed=2194.,throttle=.71,course=19.)
    if k=='drive':helmet(down=11.,speed=1955.,throttle=.54,steer=.53,course=177.)
    if k=='dash':helmet(46.,down=20.,speed=3182.,throttle=.9,course=25.)
    if k=='idle':helmet(61.,down=24.)
    if k=='grip':helmet(52.,down=31.,pan=-31.,speed=970.,throttle=.27)
    if k=='turn':helmet(down=16.,steer=1.,speed=1870.,throttle=.74,course=88.,stand=.4)
    if k=='boots':helmet(down=61.,throttle=.71,course=79.,speed=1201.)
    if k=='sideview':helmet(down=21.,pan=83.,speed=1888.,steer=-.77,throttle=.71)
    if k=='stand':helmet(down=13.,speed=3021.,steer=-.86,throttle=.91,course=132.,stand=1.)
    if k=='landing':helmet(down=9.,speed=2312.,throttle=.42,course=288.,steer=.33,landing=1.)
    if k=='reverse':helmet(58.,down=24.,throttle=-.91,course=197.,steer=-.31,speed=-721.)
if __name__=='__main__':
    args=[s for s in sys.argv[1:]if not s.startswith('--')]
    for group in args or ['exterior','interior','rider','aftermath']:
        for k in {'axle':'tire bare strut','exterior':'front rear side cargo engine winch suspension low top',
                  'interior':'ride drive dash idle grip turn boots stand landing reverse sideview',
                  'rider':'pilot lock fit jump bank clasp','aftermath':'damage wreck wreckback wrecklow fragment'}.get(group,group).split():
            if k in ('tire','bare','strut'):standalone(k)
            else:inspect(k)

