"""Offline cameras for Mistral 26. Inspect output directly from the BWM files."""
from mistral_core import *
import look
look.DEST=DEST

def fields():
    path=WORK/'mistralGround.bwm'
    if path.exists():return (path,O)
    m=begin('MistralGround',997)
    for i in range(-13,13):
        for j in range(-13,13):
            c=V(i*414.+207.,j*414.+207.,-.7)
            panel(c,X*414.,Y*414.,paint('8a7f64',.94,.04,0,1,'mgrit')*rnd(.978,1.022),Z)
    m.save(path)
    return (path,O)
def location(g,p):
    return rot(V(p),Z,LOCATIONS[g][2])+LOCATIONS[g][1]
def arrange(name,pos,yaw=.0,pitch=.0,roll=.0):
    path=DEST/(name+'.bwm')
    if not yaw and not pitch and not roll:return (path,V(pos))
    output=WORK/('mistralPlace'+name+'.bwm')
    data=bytearray(path.read_bytes())
    n=struct.unpack_from('<I',data,4)[0]
    v=np.ndarray((n,),dtype=DTYPE,buffer=data,offset=12)
    rotmat=np.asarray(axes(roll,pitch,yaw))
    for k in ('p','n'):v[k]=v[k]@rotmat
    output.write_bytes(data)
    return (output,V(pos))
def read(tag):
    return json.loads((WORK/(BASE+tag+'.json')).read_text())
def scene(groups=None,low=False,scraps=True):
    meshes=[fields()]
    lights=[]
    groups=LOCATIONS if groups is None else groups
    for g in groups:
        loc=LOCATIONS[g]
        a=read(g+('Low'if low else 'Combined'))
        names=[a['name']] if low else [q['name']for q in a['pieces']]
        for name in names:meshes.append(arrange(name,loc[1],loc[2]))
        if low:continue
        for p,r in a['spots']['Lights']:
            color=(1.87,.63,.24)if r<220. else (.56,1.16,1.11)
            lights.append((location(g,p),color,r))
    if scraps:
        from mistral_contract import FRAGS
        for tag,(la,pos,yaw)in FRAGS.items():meshes.append(arrange(BASE+tag,pos,yaw))
    return meshes,lights
def air(hot=False,separate=False):
    meshes=[]
    for i,tag in enumerate(('Core','Span','Fan')):
        name=BASE+tag+('Hot'if hot else 'Cold')
        p=FLIGHT[i]
        if i and separate:
            pos,yaw,pitch,roll=((p+V(-574.,267.,7.),14.,29.,-23.)if i==1 else(p+V(-87.,132.,-433.),35.,35.,21.))
            meshes.append(arrange(name,pos,yaw,pitch,roll))
        else:meshes.append(arrange(name,p))
    return meshes,[]
def draw(tag,scene,eye,target,fov=57,light=(.66,-.81,.81),**options):
    items,lights=scene
    default=dict(size=(1120,680),samples=2,sky=(.57,.67,.76),sun=(2.29,2.14,1.91),
                 dir=light,atlas=BASE,bg=(.47,.66,.85),lights=lights)
    if '--fast'in sys.argv:default.update(size=(923,550),samples=1)
    default.update(options)
    print(tag,flush=True)
    return look.view('mistral'+tag,items,eye,target,fov,**default)
def prologue():
    draw('Air',air(),(3240.,-4302.,2260.),(61.,0.,271.),46.)
    draw('Flight',air(),(-2898.,4730.,-1160.),(-80.,179.,242.),45.,(-.53,.81,.61))
    draw('Rupture',air(True,True),(847.,3948.,2107.),(-154.,233.,192.),69.,(.32,.68,.71))
def fore(sc):
    draw('Crush',sc,(2518.,1481.,521.),(1440.,239.,164.),69.,(.63,.79,.64))
    draw('Door',sc,(1557.,774.,167.),(1216.,302.,148.),71.,(.53,.69,.76))
    draw('Nose',sc,(58.,-35.,177.),(795.,49.,155.),89.,(-.75,-.53,.71))
    draw('Bay',sc,(489.,-29.,211.),(981.,33.,188.),87.,(-.78,.53,.42))
    draw('Exit',sc,(1055.,-20.,209.),(1234.,368.,141.),82.,(-.73,.42,.76))
def aft(sc):
    draw('Tail',sc,(-67.,-147.,168.),(-956.,-193.,138.),85.,(.71,.63,.47))
    draw('Ramp',sc,(-1794.,-33.,178.),(-926.,-199.,109.),72.,(-.64,.81,.61))
    draw('Empennage',sc,(-2453.,-1720.,632.),(-1345.,-153.,477.),65.,(-.49,-.53,.71))
def wreck(sc):
    draw('Site',sc,(3151.,-4175.,3117.),(.0,.0,127.),51.)
    draw('Rest',sc,(-3587.,3438.,1698.),(-65.,112.,228.),54.,(-.59,.78,.62))
    draw('Gap',sc,(197.,-847.,166.),(-11.,57.,155.),79.,(-.33,-.77,.57))
    draw('Steel',sc,(2611.,-901.,162.),(683.,-675.,157.),70.,(.77,-.32,.68))
    draw('Span',sc,(-371.,2860.,212.),(-788.,1471.,71.),68.,(-.44,.74,.72))
    draw('Fan',sc,(1180.,1761.,168.),(604.,1802.,98.),65.,(.65,.38,.76))
def main():
    args=set(sys.argv[1:])&{'prologue','fore','aft','wreck','low'}
    if not args:args={'prologue','fore','aft','wreck','low'}
    if 'prologue'in args:prologue()
    if args&{'fore','aft','wreck'}:
        parts=None if 'wreck'in args else ['Nose','Tail']
        sc=scene(parts,scraps='wreck'in args)
        if 'fore'in args:fore(sc)
        if 'aft'in args:aft(sc)
        if 'wreck'in args:wreck(sc)
    if 'low'in args:
        draw('Low',scene(low=True),(3151.,-4175.,3117.),(.0,.0,127.),51.)
if __name__=='__main__':main()

