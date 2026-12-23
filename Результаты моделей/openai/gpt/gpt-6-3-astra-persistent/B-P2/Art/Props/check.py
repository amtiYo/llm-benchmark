"""Validate scenery meshes against their atlas, index buffers and placement notes."""
from pathlib import Path
import numpy as np
import sys,re,struct
from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'Content'/'Models'
LOD=ROOT/'Art'/'World'/'LOD'
V=np.dtype([('pos','<3f4'),('normal','<3f4'),('uv','<2f4'),('rgba','4u1'),('prop','<4f4')])
def measure(path):
    with open(path,'rb') as fp:
        tag,n,count=struct.unpack('<4sII',fp.read(12))
        assert tag==b'BWM1' and 3<=n and 3<=count and count%3==0,path
        r=np.fromfile(fp,V,n);f=np.fromfile(fp,'<u4',count).reshape(-1,3)
        assert not fp.read(1) and len(r)==n and len(f)*3==count and f.max()<n,path
    for key in ['pos','normal','uv','prop']:assert np.isfinite(r[key]).all(),(path,key)
    assert np.abs(np.linalg.norm(r['normal'],axis=1)-1).max()<2e-5,path
    assert (r['rgba'][:,3]==255).all(),path
    assert r['uv'].min()>=0 and r['uv'].max()<=1,(path,r['uv'].min(),r['uv'].max())
    p=r['prop']
    assert p.min()>=0 and p[:,[0,1,3]].max()<=1 and p[:,2].max()<=200,path
    xyz=r['pos'][f]
    area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
    assert area.min()>0,path
    return len(f),xyz.reshape(-1,3).min(axis=0),xyz.reshape(-1,3).max(axis=0)
def check(prefix='Kit'):
    names=re.findall(r'^\| ('+prefix+r'\w+) \| (\d+) \| (\d+) \| (\d+) \|',(HERE/'catalog.md').read_text(),flags=re.M)
    contents=set(p.stem for p in OUT.glob(prefix+'*.bwm'))
    assert names and contents==set(row[0] for row in names),(contents-set(row[0] for row in names),set(row[0] for row in names)-contents)
    with Image.open(OUT/(prefix+'.png')) as im:
        assert im.width==im.height and im.width in (2048,4096)
        im.verify()
    allTris=[]
    table=['Model,LOD0,LOD1,LOD2,Xmin,Ymin,Zmin,Xmax,Ymax,Zmax']
    for name,x,y,z in names:
        dims=np.array([x,y,z],float)
        a,p0,p1=measure(OUT/(name+'.bwm'))
        b,u0,u1=measure(LOD/(name+'_1.bwm'))
        c,v0,v1=measure(LOD/(name+'_2.bwm'))
        warn=[]
        if b>a or c>b:warn.append('unsorted')
        if np.max(np.abs(p1-p0-dims)/dims)>.19:warn.append('overhang')
        if np.abs(p0[2])>2.7:warn.append('contact')
        if np.max(np.abs((u1-u0)-(p1-p0))/dims)>.19:warn.append('LOD1')
        if np.max(np.abs((v1-v0)-(p1-p0))/dims)>.19:warn.append('LOD2')
        print('%s%7d %5d %5d  %s  %s'%(name.ljust(16),a,b,c,np.array2string(p1-p0,precision=1),' '.join(warn)))
        allTris.append((a,b,c))
        table.append(','.join([name,str(a),str(b),str(c),*('%.2f'%e for e in np.r_[p0,p1])]))
    print('%s models: %d. Total triangles by LOD: %s'%(prefix,len(names),str(np.sum(allTris,axis=0))))
    (HERE/(prefix+'Bounds.csv')).write_text('\n'.join(table)+'\n')
if __name__=='__main__':
    check(sys.argv[1] if len(sys.argv)>1 else 'Kit')
