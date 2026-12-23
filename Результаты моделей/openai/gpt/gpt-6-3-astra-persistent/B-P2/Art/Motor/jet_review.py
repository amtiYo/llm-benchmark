"""Offline inspection cameras using the same poses as the runtime."""
from jet_core import *
from look import view
import look,assemble
from assemble import parts
look.DEST=PRODUCTION
assemble.DEST=DEST

def sea():
    path=WORK/'jetbay.bwm'
    if path.exists():return path
    m=begin('Sea')
    mat=paint('355f6a',.35,.29,0,.26,'jseal')
    for i in range(-9,9):
        for j in range(-9,9):panel(((i+.5)*4300.,(j+.5)*4300.,-.77),X*4300.,Y*4300.,mat,Z)
    m.save(path)
    return path

def scene(tag,eye=None,target=None,fov=47,optic=False,water=True,geometry=None,keep=None,
          size=(1220,740),sun=(2.18,2.1,1.96),day=(.64,.74,.87),exposure=1.,
          dir=(.69,.75,.88),samples=2,down=.0,pan=.0,**options):
    cam,opt,gun,cols,items,aux,auto=pose(**options)
    if eye is None:eye=opt if optic else cam
    if target is None:target=eye+rot(rot(cols[0],Y,down),Z,pan)*130.
    if geometry is not None:items=[(name,O,AX)for name in geometry]
    if keep is not None:items=[it for it in items if keep(it[0])]
    if STAGE:
        import shutil
        for name,p,r,*other in items:
            if other and other[0]=='Arm':
                path=PRODUCTION/('Mot'+name+'.bwm')
                if not (WORK/path.name).exists():shutil.copyfile(path,WORK/path.name)
    with parts(items) as objects:
        if water:objects.append((sea(),O))
        return view('jet'+tag,objects,eye,target,fov,size=size,samples=samples,atlas='MotJet',
             dir=dir,sun=sun,bg=(.52,.68,.86),sky=day,exposure=exposure)

def inspect(k):
    if k=='hull':scene(k,(1246.,1326.,531.),(-43.,0.,82.),44,geometry=['Jet'])
    if k=='port':scene(k,(584.,-1521.,361.),(-47.,0.,171.),49,dir=(.51,-.71,.86))
    if k=='bow':scene(k,(1252.,1216.,557.),(-38.,0.,153.),42,yaw=13.,pitch=6.)
    if k=='profile':scene(k,(68.,1618.,236.),(-24.,.0,173.),49,yaw=.0,pitch=2.)
    if k=='astern':scene(k,(-1322.,-1121.,504.),(21.,0.,166.),43,yaw=-71.,pitch=9.,steer=.48,
                         dir=(-.72,-.83,.77))
    if k=='low':scene(k,(1252.,1216.,557.),(-38.,0.,153.),42,yaw=13.,pitch=6.,low=True,size=(930,560))
    if k=='damage':scene(k,(972.,-1461.,318.),(-68.,0.,151.),41,damaged=True,yaw=-31.,pitch=11.,dir=(.71,-.79,.61))
    if k=='jets':scene(k,(-1167.,173.,99.),(-552.,21.,46.),52,dir=(-.66,.53,.42),water=False,steer=-.63)
    if k=='reverse':scene(k,(-889.,-407.,57.),(-605.,-21.,18.),53,dir=(-.63,-.41,.56),water=False,steer=.76,throttle=-1.)
    if k=='hatch':scene(k,(-941.,321.,331.),(-408.,23.,194.),61,dir=(-.73,.54,.81))
    if k=='mast':scene(k,(277.,404.,527.),(-197.,-23.,394.),52,rotor=1.46,dir=(.64,.67,.91))
    if k=='gun':scene(k,(738.,443.,218.),(405.,0.,211.),49,yaw=-24.,pitch=4.)
    if k=='sensor':scene(k,(661.,-369.,364.),(428.,-26.,215.),47,yaw=29.,pitch=4.,dir=(.47,-.79,.61))
    if k=='sidearm':scene(k,(344.,-239.,214.),(-44.,-61.,229.),71,yaw=121.,pitch=-11.,dir=(.73,-.84,.77))
    if k=='waterline':scene(k,(1278.,763.,13.),(-21.,0.,184.),44,yaw=31.,pitch=8.,dir=(.76,.81,.39))
    def cabin(fov=92,optic=False,**kw):
        scene(k,inside=not optic,optic=optic,fov=fov,size=(1264,711),
              day=(.49,.62,.86),sun=(2.91,2.66,2.38),dir=(.62,-.69,.88),exposure=1.14,**kw)
    if k=='bridge':cabin(speed=1135.,throttle=.37,course=68.)
    if k=='pilot':cabin(98,yaw=7.,pitch=-1.,steer=.52,speed=1840.,throttle=.76,course=105.)
    if k=='helm':cabin(81,down=22.,yaw=6.,steer=-.7,speed=2590.,throttle=1.,course=327.)
    if k=='console':cabin(71,down=26.,yaw=34.,steer=.58,speed=1787.,throttle=.7,course=44.)
    if k=='alert':cabin(84,down=16.,yaw=-17.,steer=1.,speed=2149.,throttle=.85,course=-19.)
    if k=='portglass':cabin(94,down=4.,yaw=-69.,steer=1.,speed=1934.,throttle=.77,course=-57.)
    if k=='starboard':cabin(94,down=1.,yaw=71.,steer=-.64,speed=921.,throttle=.31,course=153.)
    if k=='optic':cabin(34,optic=True,yaw=-112.,pitch=-10.)
    if k=='aft':cabin(88,yaw=117.,pitch=-6.)
    if k=='wreck':scene(k,(877.,1281.,486.),(-12.,0.,93.),49,geometry=['JetWreck'])
    if k=='list':scene(k,(-988.,1088.,694.),(18.,0.,88.),49,geometry=['JetList'],dir=(-.59,.66,.82))
if __name__=='__main__':
    args=[s for s in sys.argv[1:]if not s.startswith('--')]
    for group in args or ['exterior','interior']:
        for k in {'exterior':'bow port profile astern low damage waterline',
                  'interior':'bridge pilot helm alert console starboard optic',
                  'close':'jets reverse hatch mast gun sensor sidearm',
                  'aftermath':'wreck list'}.get(group,group).split():
            inspect(k)
