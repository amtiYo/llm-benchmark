"""Rebind the hangar identification plates while preserving every baked vertex."""
from shared import DEST,TEMP,REGIONS,O,look,pieces
from sheet import SIZE
import struct,sys
import numpy as np

# Counts include the inside and outside plates on the rear wall.
PLATES={'AeroHFrontA':1,'AeroHFrontC':1,'AeroHNorthB':1,'AeroHSouthB':1,
        'AeroHRearB':2,'AeroHangarLow':4}
VERSIONS=('03','05')
def altered(name,number):
    return name+number if name in PLATES else name
def remap(name,number):
    data=bytearray((DEST/(name+'.bwm')).read_bytes())
    n=struct.unpack_from('<I',data,4)[0]
    uv=np.ndarray((n,13),'<f4',data,12)[:,6:8]
    old=np.array(REGIONS['hangarid']).reshape(2,2)/SIZE
    change=((uv>=old[0])&(uv<=old[1])).all(axis=1)
    assert change.sum()==PLATES.get(name,0)*4,(name,change.sum())
    if not change.any():return
    new=np.array(REGIONS['hangar'+number]).reshape(2,2)/SIZE
    assert np.all((uv[change]==old[0])|(uv[change]==old[1]))
    uv[change]=np.where(uv[change]==old[0],new[0],new[1])
    return data
def make(check=False):
    for name in pieces('H')+['AeroHangarLow']:
        for number in VERSIONS:
            data=remap(name,number)
            if not data:continue
            path=DEST/(altered(name,number)+'.bwm')
            if check:
                assert path.read_bytes()==data,path
            else:
                stage=TEMP/path.name
                stage.write_bytes(data)
                stage.replace(path)
    if check:print('Vega Field hangar versions verified including distant meshes')
def preview():
    for number in VERSIONS:
        names=[altered(name,number) for name in pieces('H')]
        items=[(DEST/(name+'.bwm'),O) for name in names]
        look.view('number'+number,items,(2220,1722,345),(1372,1533,461),46,
                  size=(960,582),samples=3,atlas='Aero',dir=(.88,.5,.56))
        low=altered('AeroHangarLow',number)
        look.view('hangarlow'+number,[(DEST/(low+'.bwm'),O)],(-3398,3476,1044),
                  (-620,406,545),56,size=(1130,600),atlas='Aero',dir=(-.66,.86,.61))
if __name__=='__main__':
    if 'look' not in sys.argv:make()
    if 'save' not in sys.argv:preview()
