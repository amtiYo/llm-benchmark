"""True scale views of the ferry modules in a neutral harbor environment."""
from ferry_core import *
from look import view
import sys,re
def sea_floor():
    file=WORK/'ferry_sea.bwm'
    if file.exists():return file
    ground=begin('Sea')
    mat=paint('416d77',.35,.27,0.,.61,'fgrit')
    tiled((.0,.0,-3.),X*145000.,Y*145000.,Z,mat,(6801.,6801.),.14)
    ground.save(file)
    return file
def inspect(tag,eye,target,fov,full=True,temp=False,size=(1232,728),
            sky=(.57,.72,.91),sun=(2.51,2.38,2.19),dir=(.69,.75,.88),
            exposure=1.04,samples=2,lights=(),skip=(),sea=True):
    path=WORK if temp else DEST
    header=WORK/'Ferry.inl' if temp else HERE/'Ferry.inl'
    names=re.findall(r'\{TEXT\("(MotFerry[A-Za-z0-9]+)"\), BWAero::',header.read_text())
    if not full:names=['MotFerryLow']
    assert names
    things=[(path/(name+'.bwm'),O)for name in names if name[8:] not in skip]
    if sea:things.append((sea_floor(),O))
    return view('ferry'+tag,things,eye,target,fov,size=size,samples=samples,atlas='MotFerry',
       sky=sky,sun=sun,bg=(.55,.72,.91),dir=dir,exposure=exposure,lights=lights)
def outside(t=False):
    for k in ('bow','stern','lane','starboard','sternshelter','forward','board','far'):
        basic(k,t)
def basic(k,t=False):
    def see(*a,**kw):return inspect(*a,temp=t,**kw)
    def saloon(*a,**kw):
        lights=[((x,0.,1070.),(2.84,2.52,2.08),521.)for x in (3360.,4010.,4990.,5710.)]
        see(*a,sky=(.31,.42,.56),lights=lights,**kw)
    if k=='room':saloon('room',(3230.,27.,977.),(4630.,-81.,933.),88)
    if k=='galley':saloon('galley',(4761.,186.,979.),(5432.,-336.,953.),79)
    if k=='lounge':saloon('lounge',(4213.,-111.,964.),(3531.,311.,944.),83,dir=(.51,.71,.37))
    if k=='stairs':see('stairs',(1430.,509.,494.),(2092.,721.,746.),89,dir=(-.66,-.81,.73))
    if k=='landing':see('landing',(2549.,495.,978.),(3855.,42.,943.),83,dir=(-.69,.75,.91))
    if k=='aft':see('aft',(1242.,-23.,978.),(3540.,.0,994.),90,dir=(-.62,-.69,.73))
    if k=='launch':see('launch',(2968.,1344.,1118.),(3550.,814.,972.),66,dir=(-.62,.76,.83))
    if k=='port':see('port',(3073.,-729.,971.),(4593.,-681.,947.),88,dir=(-.58,-.81,.46))
    if k=='foredeck':see('foredeck',(7604.,-151.,965.),(8275.,116.,901.),88)
    if k=='salonaft':see('salonaft',(5980.,42.,968.),(5340.,-217.,925.),82)
    if k=='sundeck':see('sundeck',(2802.,-235.,1320.),(5051.,85.,1321.),84,dir=(-.63,-.69,.75))
    if k=='stack':see('stack',(4647.,1830.,1616.),(3360.,399.,1481.),49)
    if k=='wheelhouse':see('wheelhouse',(5684.,.0,1325.),(6322.,.0,1275.),91,
          sky=(.41,.54,.67),lights=[((x,0.,1399.),(2.84,2.52,2.08),521.)for x in (5790.,6238.)])
    if k=='control':see('control',(6107.,84.,1326.),(6289.,-31.,1282.),84,sky=(.47,.56,.67))
    if k=='chart':see('chart',(5978.,116.,1323.),(5728.,339.,1268.),79,sky=(.47,.56,.67))
    if k=='radar':see('radar',(7038.,864.,1899.),(5963.,61.,1778.),62)
    if k=='stairbow':see('stairbow',(7466.,111.,978.),(7070.,289.,1142.),79)
    if k=='aftstack':see('aftstack',(5120.,93.,1333.),(3470.,.0,1488.),78)
    if k=='entry':see('entry',(4846.,-58.,1324.),(5732.,.0,1292.),84,dir=(-.64,-.8,.73))
    if k=='gone':see('gone',(7446.,117.,1320.),(6312.,.0,1321.),68,
                   skip=('GlassFront1','GlassFront2','SunReturn1'))
    if k=='bow':see('bow',(13241.,6643.,2826.),(5190.,.0,789.),42)
    if k=='stern':see('stern',(-4747.,-7232.,3240.),(3660.,.0,775.),43,dir=(-.59,-.84,.77))
    if k=='lane':see('lane',(-1436.,.0,443.),(3541.,.0,998.),62,dir=(-.66,-.83,.77))
    if k=='starboard':see('starboard',(4730.,10128.,1669.),(4690.,.0,915.),53)
    if k=='sternshelter':see('sternshelter',(-1898.,2784.,1088.),(2138.,.0,754.),48,dir=(-.69,.76,.76))
    if k=='forward':see('forward',(9804.,-2382.,1044.),(7372.,.0,807.),56,dir=(.54,-.84,.72))
    if k=='board':see('board',(81.,-247.,481.),(2046.,42.,669.),88,dir=(-.69,.62,.86))
    if k=='far':see('far',(13241.,6643.,2826.),(5190.,.0,789.),42,full=False,size=(982,601))
if __name__=='__main__':
    args=sys.argv[1:]
    temp='--temp' in args
    if temp:args.remove('--temp')
    for k in args or ['exterior']:
        if k=='exterior':outside(temp)
        else:basic(k,temp)
