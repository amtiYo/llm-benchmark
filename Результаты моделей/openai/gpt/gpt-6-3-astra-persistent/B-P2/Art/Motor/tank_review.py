"""Independent C++ pose and material inspections of a complete Cairn 74."""
import sys
from tank_core import *
from look import view
from assemble import parts

def ground():
    path=WORK/'tarmac.bwm'
    if path.exists():return path
    m=begin('Tarmac')
    panel((0,0,-.72),X*57000,Y*57000,paint('aaa08a',.91,.04,0,.81),Z)
    m.save(path)
    return path

def scene(tag,eye=None,target=None,fov=47,optic=False,base=True,hull=False,size=(1220,740),
          sun=(2.18,2.1,1.96),day=(.64,.74,.87),exposure=1.,dir=(.69,.75,.88),
          samples=2,**options):
    cam,opt,gun,cols,items=pose(**options)
    if eye is None:eye=opt if optic else cam
    if target is None:target=eye+cols[0]*130.
    if hull:items=items[:1]+items[4:]
    with parts(items) as objects:
        if base:objects.append((ground(),O))
        return view('tank'+tag,objects,eye,target,fov,size=size,samples=samples,atlas='MotTank',
             dir=dir,sun=sun,bg=(.52,.68,.86),sky=day,exposure=exposure)

def shell():
    scene('frontshell',(781,838,431),(54,0,86),46,hull=True)
    scene('rearshell',(-816,-836,462),(-46,0,107),46,hull=True,dir=(-.51,-.89,.63),damaged=True)
    scene('skirts',(206,898,158),(0,0,108),51,hull=True,damaged=True)
    scene('shelllow',(713,998,394),(46,0,80),48,hull=True,low=True,size=(838,486))
def exterior():
    scene('advance',(1086,991,482),(142,-59,146),47,yaw=-11.,pitch=2.,travel=51.2)
    scene('lowangle',(1039,-825,206),(175.,57.,144.),48,yaw=8.,pitch=-4.,dir=(.52,-.96,.79))
    scene('damaged',(-974,857,501),(51,63,128),52,yaw=34.,pitch=11.,dir=(-.66,.934,.66),damaged=True)
    scene('rear',(-1066,-749,382),(-108.,-139.,132.),48,yaw=-81.,pitch=3.,dir=(-.77,-.61,.91))
    scene('side',(91,1391,241),(117.,0.,132.),49,yaw=.0,pitch=.0)
    scene('distant',(935,-928,441),(148.,42.,154.),48,yaw=5.,pitch=.0,low=True,size=(818,488),dir=(.6,-.84,.93))

def interior():
    def inspect(tag,yaw,pitch,course,speed,fov=91,optic=False,**options):
        scene(tag,inside=not optic,optic=optic,yaw=yaw,pitch=pitch,course=course,speed=speed,fov=fov,
            base=False,size=(1240,698),day=(.47,.66,.97),exposure=1.14,**options)
    inspect('pit',0,0,0,0)
    inspect('cross',67,2,23,1114)
    inspect('rise',146,22,-64,118,104,fire=.58)
    inspect('dip',-107,-10,38,-404,85,damaged=True)
    inspect('optic',43,-10,0,0,24,True)
    inspect('opticlevel',-121,0,0,0,24,True)
def wreck():
    def show(tag,eye,target,fov,light,low=False):
        body=DEST/('MotTankWreck'+('Low' if low else '')+'.bwm')
        view('tank'+tag,[(body,O),(ground(),O)],eye,target,fov,
             size=(824,496) if low else (1220,740),samples=2,atlas='MotTank',dir=light,
             sun=(2.18,2.1,1.96),bg=(.52,.68,.86),sky=(.64,.74,.87))
    show('wreck',(1111,761,483),(104,-63,129),48,(.69,.75,.88))
    show('wreckdrive',(-899,794,329),(-94,42,112),48,(-.49,.74,.69))
    show('wreckfront',(907,-987,234),(112,-68,112),44,(.42,-.75,.78))
    show('wreckengine',(-718,-881,592),(-53,-98,118),49,(-.76,-.81,.75))
    show('wrecklow',(1111,761,483),(104,-63,129),48,(.69,.75,.88),True)
if __name__=='__main__':
    for mode in sys.argv[1:] or ['exterior','interior','wreck']:
        {'shell':shell,'exterior':exterior,'interior':interior,'wreck':wreck}[mode]()
