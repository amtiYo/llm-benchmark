"""True rig views of the Skua T.9 export in motion and at rest."""
import sys
from wing_core import *
from look import view
from assemble import parts

def tarmac():
    path=WORK/'tarmac.bwm'
    if path.exists():return path
    m=begin('Tarmac')
    panel((0,0,-.8),X*57000,Y*57000,paint('aaa08a',.91,.04,0,.81),Z)
    m.save(path)
    return path

def scene(tag,eye=None,target=None,fov=47,optic=False,ground=False,keep=None,
          size=(1220,740),sun=(2.18,2.1,1.96),day=(.64,.74,.87),exposure=1.,
          dir=(.69,.75,.88),samples=2,down=.0,pan=.0,**options):
    cam,opt,gun,cols,items=pose(**options)
    if eye is None:eye=opt if optic else cam
    if target is None:target=eye+rot(rot(cols[0],Y,down),Z,pan)*130.
    if keep is not None:items=[it for it in items if keep(it[0])]
    with parts(items) as objects:
        if ground:objects.append((tarmac(),O))
        return view('wing'+tag,objects,eye,target,fov,size=size,samples=samples,atlas='MotWing',
             dir=dir,sun=sun,bg=(.52,.68,.86),sky=day,exposure=exposure)

def accessories():
    for k in (0,1):
        scene(('prop','spun')[k],(793,421,231),HUB,46,power=k,keep=lambda name:'Prop' in name or 'Blur' in name,size=(876,655))
    scene('frontwheel',(501,-311,141),(235,0,66),34,ground=True,dir=(.62,-.69,.73),
          keep=lambda name:'Nose' in name or 'Door' in name or 'Front' in name,size=(758,602))
    scene('mainwheel',(191,393,107),(-44,182,68),36,ground=True,dir=(.62,.68,.91),
          keep=lambda name:'Gear' in name or 'Main' in name,size=(758,602))
def exterior():
    scene('park',(1124,1221,463),(-38,16,143),45,ground=True,rotor=.27)
    scene('deck',(713,-1254,194),(-67,-10,144),46,ground=True,rotor=.74,dir=(.47,-.91,.73))
    scene('approach',(1319,-662,4.),(12.,44.,91.),48,gear=1.,flaps=.91,power=.51,lift=.54,
          rudder=.42,turn=.31,dir=(.83,-.68,.73))
    scene('bank',(-881,1167,896),(-148,31,159),51,gear=.0,turn=-.78,rotor=.87,
          flaps=.0,power=.83,rudder=.49,lift=.47,dir=(-.51,.74,.91))
    scene('belly',(338,309,-1521),(-37,0,131),49,gear=.0,power=.64,dir=(.39,.51,-.71))
    scene('side',(64.,1427.,241.),(-65.,42.,162.),49,gear=.43,power=.5,flaps=.49)
    scene('rear',(-1131,-729,316),(-84,-29,161),48,gear=.0,power=.83,lift=.87,
          turn=.63,rudder=.81,dir=(-.76,-.66,.75),damaged=True)
    scene('distant',(1124,1221,463),(-38,16,143),45,ground=True,rotor=.27,
          low=True,size=(881,518))
    scene('farbank',(-881,1167,896),(-148,31,159),51,gear=.0,turn=-.78,rotor=.87,
          flaps=.0,power=.83,rudder=.49,lift=.47,dir=(-.51,.74,.91),low=True,size=(881,518))
    scene('flight',(-1272.,-784.,587.),(-94.,0.,153.),43,power=.84,gear=0.,pitch=16.,
          turn=-.51,lift=.44,flaps=.18,rotor=5223.,dir=(-.7,-.82,.76))
def interior():
    def inspect(tag,fov=91,optic=False,**options):
        scene(tag,inside=not optic,optic=optic,fov=fov,size=(1240,698),
              day=(.47,.66,.97),sun=(2.83,2.77,2.44),dir=(.62,-.69,.88),
              exposure=1.14,**options)
    inspect('pit',flaps=.39,gear=1.,throttle=.4,power=.5)
    inspect('pilot',course=68.,gear=0.,throttle=.84,power=.94,rotor=9.,speed=8400.,pitch=8.,altitude=45500.,bank=28.,turn=.45,lift=.31)
    inspect('climb',104,course=175.,gear=.31,throttle=1.,power=.95,rotor=1.,speed=4634.,pitch=16.,
            altitude=21100.,bank=-44.,turn=-1.,lift=1.,flaps=.37)
    inspect('dive',85,course=-118.,gear=0.,throttle=.05,power=.26,rotor=2.74,speed=13240.,pitch=-26.,
            altitude=118700.,bank=73.,turn=1.,lift=-1.,damaged=True)
    inspect('gauges',67,down=19.,course=127.,gear=.73,throttle=.83,power=.64,rotor=.76,speed=8980.,
            pitch=9.,altitude=181300.,bank=28.,turn=.7,lift=.38,flaps=.36)
    inspect('console',78,down=31.,pan=-21.,course=-129.,gear=1.,throttle=.1,power=.16,
            speed=135.,flaps=.58)
    inspect('optic',29,optic=True,power=.84,gear=.0)
def aftermath():
    def damage(tag,eye,target,fov,dir,asset='WingWreck',size=(1198,707)):
        view('wing'+tag,[asset,(tarmac(),O)],eye,target,fov,size=size,samples=2,atlas='MotWing',
             dir=dir,sun=(2.51,2.38,2.23),bg=(.52,.68,.86),sky=(.64,.74,.87),exposure=1.14)
    damage('wreck',(1111.,1111.,552.),(-44.,.0,98.),44.,(.63,.71,.88))
    damage('wreckport',(746.,-1289.,313.),(-17.,-23.,117.),45.,(.52,-.63,.88))
    damage('wreckdeck',(-668.,991.,821.),(-73.,73.,102.),43.,(-.71,.76,.93))
    damage('wrecklow',(1111.,1111.,552.),(-44.,.0,98.),44.,(.63,.71,.88),
           'WingWreckLow',(881,519))
    damage('wreckglass',(-4.,-564.,391.),(-1.,.0,152.),47.,(.51,-.66,.96))
    view('wingtip',['WingTip'],(251.,-283.,175.),O,43.,size=(826,571),samples=2,atlas='MotWing',
         dir=(.63,-.62,.76),sun=(2.51,2.38,2.23),sky=(.64,.74,.87),exposure=1.14)

if __name__=='__main__':
    for mode in sys.argv[1:] or ['accessories','exterior','interior','aftermath']:
        {'accessories':accessories,'exterior':exterior,'interior':interior,'aftermath':aftermath}[mode]()
