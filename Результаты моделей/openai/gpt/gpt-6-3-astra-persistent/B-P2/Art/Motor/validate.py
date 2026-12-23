"""Integrity checks on exported BWM geometry. No engine or external assets needed."""
from pathlib import Path
import numpy as np
import struct
from forge import DEST
def check(path):
    data=path.read_bytes()
    sig,n,nt=struct.unpack_from('<4sII',data)
    assert sig==b'BWM1' and len(data)==12+52*n+4*nt and nt%3==0, path
    a=np.ndarray(shape=(n,13),dtype='<f4',buffer=data,offset=12)
    ix=np.frombuffer(data,dtype='<u4',offset=12+52*n,count=nt).reshape(-1,3)
    v=a[:,:3].astype('d');nn=a[:,3:6].astype('d')
    assert np.isfinite(a[:,:8]).all() and np.isfinite(a[:,9:]).all()
    assert ix.min()>=0 and ix.max()<n
    assert a[:,6:8].max()<=1 and a[:,6:8].min()>=0
    assert a[:,9:].min()>=0 and a[:,9:11].max()<=1 and a[:,12].max()<=1
    norm=np.linalg.norm(nn,axis=1)
    badn=(np.abs(norm-1)>.0005).sum()
    f=v[ix];fn=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]);area=np.linalg.norm(fn,axis=1)
    dot=np.sum(fn*nn[ix].mean(axis=1),axis=1)
    badface=(area<1e-8).sum();rev=(dot>1e-8).sum()
    return len(ix),len(a),int(badn),int(badface),int(rev)
def main():
    rows=[]
    for path in sorted(DEST.glob('Mot*.bwm')):
        r=check(path);rows.append(r)
        if max(r[2:]):print(path.name,r)
    print(f'{len(rows)} meshes. Triangles, vertices, normal errors, null triangles, reversed against average normals:')
    print(np.sum(rows,axis=0))
if __name__=='__main__':main()
