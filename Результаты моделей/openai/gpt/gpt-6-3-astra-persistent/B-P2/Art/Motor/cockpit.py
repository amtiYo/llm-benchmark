"""Rigged first-person inspections driven by the actual C++ vehicle transforms."""
from forge import *
from look import view
from assemble import parts
import sys
EXE=WORK/'test_pose'
def rig(kind,yaw=0,pitch=0,turn=0,fire=0,gun=False,throttle=0,lift=0,speed=0,bank=0,inside=True,course=0):
    if not EXE.exists() or any(EXE.stat().st_mtime<file.stat().st_mtime for file in [HERE/'test_pose.cpp',*HERE.glob('*.inl')]):
        subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-Werror','-O2',str(HERE/'test_pose.cpp'),'-o',str(EXE)],check=True)
    arg=[kind,yaw,pitch,turn,fire,int(gun),throttle,lift,speed,bank,int(inside),course]
    lines=subprocess.check_output([EXE,'--preview',*map(str,arg)],text=True).splitlines()
    def vectors(data):
        v=list(map(float,data))
        return [V(*v[i:i+3]) for i in range(0,len(v),3)]
    eye,opt,muz,*basis=vectors(lines[0].split())
    items=[]
    for row in lines[1:]:
        name,atlas,*nums=row.split()
        loc,*m=vectors(nums)
        items.append((name[3:],loc,m,atlas if atlas!='Mot' else None))
    return eye,opt,muz,basis,items
def see(tag,kind,down=0,across=0,optic=False,fov=91,samples=2,**kw):
    eye,opt,muz,basis,items=rig(kind,**kw)
    eye=opt if optic else eye
    look=rot(rot(basis[0],basis[1],down),Z,across)
    bg=(.53,.73,.96)if kind!=2 else(.72,1.1,1.47)
    with parts(items)as scene:
        view('drive'+tag,scene,eye,eye+look*155,size=(1240,698),samples=samples,fov=fov,
             sun=(2.83,2.77,2.44),sky=(.47,.66,.97),dir=(.62,-.69,.88),bg=bg,exposure=1.14)
def ride(k):
    if k==0:
        see('apc',0)
        see('cardapc',0,course=28,yaw=63,pitch=3)
        see('apcrise',0,yaw=132,pitch=40,fire=.68,course=141)
        see('apcdip',0,yaw=-157,pitch=-12)
        see('apcoptic',0,yaw=92,pitch=-12,optic=True,fov=46)
    if k==1:
        see('boat',1)
        see('cardhelm',1,course=273,yaw=54,across=-18,down=22,fov=57,throttle=.7,speed=1852)
        see('boatport',1,down=22,turn=-1,throttle=.81,speed=1804)
        see('boatstbd',1,down=21,turn=1,throttle=-.83,speed=-450)
        see('boatturn',1,down=27,across=51,turn=.12,throttle=.96,speed=1720,course=88)
        see('boatoptic',1,yaw=-32,pitch=2,optic=True,fov=53)
    if k==2:
        see('heli',2)
        see('cardpilot',2,down=25,fov=64,course=90,turn=.5,throttle=.72,lift=.35)
        see('helidive',2,down=23,turn=.55,throttle=.92,lift=.85,bank=29,course=297)
        see('helibank',2,across=-35,down=30,turn=-1,throttle=-.93,lift=-.79,bank=-41)
        see('helilow',2,down=41,turn=1,throttle=.88,lift=1,bank=38)
        see('helioptic',2,yaw=-40,pitch=-38,optic=True,fov=39)
    if k==3:
        see('jeep',3)
        see('cardroad',3,course=268,across=37,turn=.81,down=22,fov=59,speed=1170)
        see('jeepdash',3,down=18,throttle=1,speed=2800)
        see('jeepturn',3,down=16,turn=-1,throttle=.71,speed=1470)
        see('jeepcross',3,down=29,turn=.94,throttle=-.8,speed=-910,course=241)
        see('jeepdeep',3,down=53,across=18,turn=.07,throttle=.33,speed=960)
        see('gun',3,gun=True)
        see('gundown',3,gun=True,pitch=-12,yaw=49,fire=.51)
        see('gunup',3,gun=True,pitch=38,yaw=140)
        see('guntop',3,gun=True,pitch=64,yaw=170)
        see('gunoptic',3,gun=True,pitch=31,yaw=87,optic=True,fov=43)
if __name__=='__main__':
    for k in (list(map(int,sys.argv[1:])) or range(4)):ride(k)
