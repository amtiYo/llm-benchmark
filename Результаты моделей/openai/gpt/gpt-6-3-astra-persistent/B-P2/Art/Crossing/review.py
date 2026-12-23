"""Inspect final geometry and test data with the original offline rasterizer."""
from foundry import *
import functools,shutil
from pathlib import Path
look.DEST=OUTPUT

@functools.cache
def controls():
    exe=CACHE/'check'
    src=ROOT/'check.cpp'
    if not exe.exists()or any(f.stat().st_mtime>exe.stat().st_mtime for f in (src,*ROOT.glob('*.inl'))):
        subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-Werror','-O2',str(src),'-o',str(exe)],check=True)
    return exe
def pose(opening,gate,low=False):
    rows=subprocess.check_output([controls(),'--pose',*map(str,(opening,gate,int(low)))],text=True).splitlines()
    return parse_pose(rows)
def parse_pose(rows):
    out=[]
    for row in rows:
        tag,*v=row.split()
        nums=[float(q)for q in v]
        p,*u=[V(*nums[i:i+3])for i in range(0,len(v),3)]
        out.append((tag[5:],p,u))
    return out
def meshpath(name):
    return DEST/(name+'.bwm')if name.startswith('MotJet')else OUTPUT/('Cross'+name+'.bwm')
def load(name):
    data=meshpath(name).read_bytes()
    sig,n,nt=struct.unpack_from('<4sII',data)
    assert sig==b'BWM1'
    a=np.frombuffer(data,dtype=DTYPE,offset=12,count=n).copy()
    i=np.frombuffer(data,dtype='<u4',offset=12+n*52,count=nt).copy().reshape(-1,3)
    return a,i
def ocean():
    path=CACHE/'cross_sea.bwm'
    if path.exists():return path
    m=create('Water')
    for i in range(-9,9):
        for j in range(-9,9):
            c=V(i*6100.,j*6100.,-981.)
            panel(c,X*6100.,Y*6100.,paint('315968',.38,.29,.0,.13),Z)
    m.save(path)
    return path
def rig(name,loc=O,axes=AX,low=False,skip=()):
    names=[FAMILIES.proxies[name]] if low else FAMILIES.modules[name]
    return [(g,loc,axes)for g in names if g not in skip]
def render(tag,items,eye,target,fov=54.,size=(1216,724),samples=2,sky=(.56,.68,.86),
           sun=(2.51,2.38,2.17),dir=(.71,.62,.94),exposure=1.,lights=(),sea=True):
    to_remove=[];things=[]
    try:
        for i,(tag0,loc,axes) in enumerate(items):
            path=meshpath(tag0)
            if not np.allclose(axes,AX):
                a,idx=load(tag0)
                a['p']=a['p']@np.asarray(axes)
                a['n']=a['n']@np.asarray(axes)
                file=CACHE/('transformed%d.bwm'%i)
                with open(file,'wb')as f:
                    f.write(struct.pack('<4sII',b'BWM1',len(a),idx.size));f.write(a.tobytes());f.write(idx.tobytes())
                path=file;to_remove.append(file)
            if tag0.startswith('MotJet'):
                if TEMP and not (CACHE/'MotJet.png').exists():shutil.copyfile(DEST/'MotJet.png',CACHE/'MotJet.png')
                things.append((path,V(loc),'MotJet'))
            else:things.append((path,V(loc)))
        if sea:things.append((ocean(),O))
        return look.view(tag,things,eye,target,fov,size=size,samples=samples,atlas='Cross',
                     dir=dir,sun=sun,bg=(.52,.68,.86),sky=sky,exposure=exposure,lights=lights)
    finally:
        for file in to_remove:file.unlink()
def fixed(k):
    m=rig('Light')
    if k=='profile':render(k,m,(2120.,2722.,644.),(1172.,.0,126.),57.)
    if k=='low':render(k,rig('Light',low=True),(2120.,2722.,644.),(1172.,.0,126.),57.)
    if k=='port':render(k,m,(-414.,-1947.,538.),(1056.,.0,109.),67.,dir=(-.63,-.83,.64))
    if k=='plate':render(k,m,(1446.,1344.,376.),(1196.,498.,271.),52.)
    if k=='ramp':render(k,rig('Ramp'),(-342.,1276.,527.),(525.,.0,67.),66.)
    if k=='road':render(k,m+rig('Fixed',X*2400.),(18.,146.,158.),(1186.,106.,97.),90.,dir=(-.75,.65,.71))
    if k=='walk':render(k,m+rig('Fixed',X*2400.),(191.,432.,166.),(895.,426.,15.),89.,dir=(-.75,.58,.72))
    if k=='grate':render(k,m,(496.,-432.,166.),(579.,-452.,43.),93.,dir=(-.75,.58,.72))
    if k=='underside':render(k,m,(431.,1046.,-745.),(1171.,.0,-61.),79.,dir=(-.71,.51,.47))
    if k=='night':
        render(k,m+rig('Fixed',X*2400.),(18.,116.,167.),(1286.,57.,117.),86.,
               sun=(.06,.07,.09),sky=(.09,.11,.14),exposure=1.5,
               lights=[((1200.,s*268.,632.),(6.6,5.6,4.7),1021.)for s in S])
def supports():
    m=rig('Light')+rig('Fixed',X*2400.)+rig('Fixed',X*-2400.)
    for x in (-2400.,.0,2400.,4800.):m+=rig('Pier',X*x)
    render('coastal',m,(3977.,6011.,1228.),(1394.,.0,-144.),64.)
    render('piers',m,(902.,2213.,-323.),(306.,.0,-387.),58.)
    render('crossing',m,(1105.,1718.,-837.),(1143.,.0,-594.),85.)
    render('service',m,(-614.,-903.,-633.),(-17.,-285.,-482.),57.,dir=(-.66,-.81,.42))
    m=rig('Fixed',X*-2400.)+rig('Pivot')+rig('Switch',SWITCH)+[it for i,it in enumerate(pose(1.,.0))if i in (2,8)]
    render('controls',m,(-691.,371.,151.),(-492.,364.,118.),42.,dir=(-.77,-.72,.71))
    render('gatehouse',m,(-991.,67.,158.),(-310.,-102.,173.),73.,dir=(-.71,.66,.79))
    render('signal',m,(-703.,-184.,186.),(-384.,-364.,226.),39.,dir=(-.79,.65,.68))
def bascule(op,gate,low=False,snapshot=False):
    m=rig('Light',X*-2400.,low=low)+rig('Fixed',X*2400.,low=low)
    m+=rig('Pier',X*-2400.,low=low)+rig('Pier',X*4800.,low=low)
    for p,r in ((O,AX),(X*2400.,(-X,-Y,Z))):
        m+=rig('Pivot',p,r,low=low)
        m+=rig('Switch',p+V(*(np.asarray(SWITCH)@np.asarray(r))),r,low=low)
    if snapshot:m.append(('OpenLow' if op else 'ClosedLow',O,AX))
    else:m+=pose(op,gate,low)
    return m
def drawbridge():
    for tag,o,g in (('open',1.,.0),('half',.48,.0),('closed',.0,1.)):
        m=bascule(o,g)
        render(tag,m,(2668.,4163.,684.),(1172.,.0,32.),63.)
        render(tag+'lane',m,(-1206.,81.,166.),(741.,.0,102.),83.,dir=(-.66,.68,.78))
        render(tag+'drive',m,(741.,1108.,-409.),(107.,145.,-283.),64.,dir=(.63,.67,.53))
    render('openfar',bascule(1.,.0,True,True),(4068.,7101.,941.),(1172.,.0,48.),59.)
    render('closedfar',bascule(.0,1.,True,True),(4068.,7101.,941.),(1172.,.0,48.),59.)
    render('lever',bascule(.5,.0),(-663.,315.,158.),(-491.,364.,119.),47.,dir=(-.73,-.64,.81))
    render('warning',bascule(.0,.56),(-778.,37.,186.),(-314.,-198.,229.),62.,dir=(-.79,.65,.68))
def lucerna(low=False,at=V(1200.,.0,-980.)):
    # The motor pool's own drawn bridge inspection craft, centered below the opening.
    r=(-Y,X,Z)
    s='Low' if low else ''
    m=[('MotJet'+s,at,r),('MotJetMount'+s,at-Y*353.+Z*119.,r),('MotJetGun'+s,at-Y*371.+Z*214.,r)]
    if not low:
        m+=[('MotJetBarrel',at-Y*371.+Z*214.,r),('MotJetRadar',at+Y*208.+Z*468.,r)]
        for t in S:
            m+=[('MotJetDrive',at+Y*595.+X*t*84.-Z*4.,r),('MotJetHood',at+Y*622.+X*t*84.+Z*10.,r)]
    return m
def channel():
    m=bascule(.0,1.)+lucerna(at=V(1200.,-252.,-980.))
    render('beneath',m,(192.,-2251.,-796.),(1164.,.0,-615.),69.,dir=(.43,-.68,.37))
    m=bascule(1.,.0)+lucerna(at=V(1200.,-296.,-980.))
    render('passage',m,(-718.,-3543.,611.),(1106.,.0,-119.),63.,dir=(-.42,-.79,.81))
    render('watch',m,(1201.,-2636.,-764.),(1140.,.0,-310.),73.,dir=(.71,-.79,.56))
def fracture(bay,side,edge,low=False):
    rows=subprocess.check_output([controls(),'--fracture',*map(str,(bay,side,edge,int(low)))],text=True).splitlines()
    return parse_pose(rows)[0]
def broken():
    # Entire center-left bay absent, one lane of the next gone and some catwalk missing.
    skip=FAMILIES.modules['Fixed'][9:18]+['Lane2R','Barrier2R','Walk2R','Truss2R','LampR','LampL']
    m=rig('Light',skip=skip)+rig('Pier')+rig('Pier',X*2400.)+rig('Light',X*2400.)
    for b,s,e in ((0,-1,0),(0,1,0),(2,-1,1),(2,-1,2),(3,1,1)):m.append(fracture(b,s,e))
    render('gap',m,(324.,191.,162.),(864.,131.,-106.),94.,dir=(-.73,.59,.63))
    render('damaged',m,(635.,2025.,932.),(1126.,-85.,23.),76.,dir=(-.71,.52,.76))
    render('rebar',m,(875.,265.,53.),(1151.,-112.,-25.),69.,dir=(-.71,.52,.62))
    render('break',m,(531.,-164.,161.),(723.,-125.,-96.),78.,dir=(-.71,.52,.62))
if __name__=='__main__':
    args=[s for s in sys.argv[1:]if not s.startswith('--')]
    for group in args or ['fixed','supports','lift','channel','broken']:
        if group=='supports':supports()
        elif group=='lift':drawbridge()
        elif group=='channel':channel()
        elif group=='broken':broken()
        else:
            for k in {'fixed':'profile low port plate ramp road walk grate underside night'}.get(group,group).split():
                fixed(k)
