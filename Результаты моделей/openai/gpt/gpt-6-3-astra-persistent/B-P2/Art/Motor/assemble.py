"""Temporary, local-space assembly transforms for checking moving parts."""
from forge import *
import numpy as np
@contextmanager
def parts(items):
    paths=[];result=[]
    try:
        for k,it in enumerate(items):
            if len(it)==2:
                result.append(it);continue
            name,p,rotation,*options=it
            if len(rotation)==2:
                axis,angle=rotation
                cols=[rot(v,axis,angle) for v in AX]
            else:cols=rotation
            path=WORK/(name+str(k)+'.bwm')
            data=bytearray((DEST/('Mot'+name+'.bwm')).read_bytes())
            count=struct.unpack_from('<I',data,4)[0]
            a=np.ndarray(shape=(count,13),dtype='<f4',buffer=data,offset=12)
            r=np.asarray(cols,dtype='f')
            a[:,:3]=a[:,:3]@r
            a[:,3:6]=a[:,3:6]@r
            path.write_bytes(data);paths.append(path)
            result.append((path,p,*options))
        yield result
    finally:
        for path in paths:path.unlink(missing_ok=True)
