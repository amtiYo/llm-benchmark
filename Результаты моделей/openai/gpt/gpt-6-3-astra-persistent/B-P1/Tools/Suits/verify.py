"""Inspect exported mesh geometry and the pose bindings used by the game."""
from pathlib import Path
import re
import struct
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FORGE = ROOT / 'Content' / 'Forge'
SOURCE = ROOT / 'Source' / 'Riptide'
VERTEX = np.dtype([('v','<12f'),('c','4B')])


def read(path):
    raw = path.read_bytes()
    sig, nv, nt = struct.unpack_from('<4sII', raw)
    if sig != b'RIP1' or len(raw) != 12 + nv * VERTEX.itemsize + nt * 12:
        raise ValueError(f'Bad RIP header or file size in {path.name}')
    v = np.frombuffer(raw, VERTEX, count=nv, offset=12)
    t = np.frombuffer(raw, '<u4', offset=12 + nv * VERTEX.itemsize).reshape(nt, 3)
    return v['v'], v['c'], t


def inspect(path):
    v,c,t=read(path)
    errors=[]
    if not len(v) or not len(t) or t.max()>=len(v):
        raise ValueError('Missing vertices or triangles, or index out of bounds')
    if not np.all(np.isfinite(v)): errors.append('nonfinite vertex')
    if not np.all(c[:,3]==255): errors.append('unexpected alpha')
    if (v[:,8:10].min() < 0 or v[:,8:10].max() > 1 or v[:,10].min() < 0
            or v[:,11].max() > 7 or v[:,11].min() < 0): errors.append('material range')
    if np.max(abs(v[:,11]-v[:,11].round())) > 0: errors.append('interpolated texture index')
    if np.max(abs(np.linalg.norm(v[:,3:6],axis=1)-1))>1.e-4: errors.append('unit normals')
    if len(np.unique(t))!=len(v): errors.append('unused vertices')
    p=v[t,:3].astype(float)
    cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    area=np.linalg.norm(cross,axis=1)
    dot=np.einsum('ij,ij->i',cross,v[t,3:6].mean(1))
    flat=np.count_nonzero(area<=1.e-12)
    reverse=np.count_nonzero((dot<=0.) & (area>1.e-12))
    if flat: errors.append(f'{flat} collapsed')
    if reverse: errors.append(f'{reverse} inverted')
    return len(v),len(t),errors


def verify():
    bad,stats={},{}
    for glob in ('suit_*.rip','avian_*.rip'):
        for path in sorted(FORGE.glob(glob)):
            try:
                nv,nt,errors=inspect(path)
            except (ValueError,struct.error) as error:
                bad[path.stem]=[str(error)]
                continue
            stats[path.stem]=(nv,nt)
            if errors: bad[path.stem]=errors
    names=set()
    for header in ('SuitPoses.h','AvianPoses.h','SuitLegs.h','SuitRider.h','SuitRay.h','SuitCockpit.h','SuitLedge.h'):
        names.update(re.findall(r'TEXT\("((?:suit|avian)_[a-z0-9_]+)"\)',(SOURCE/header).read_text()))
    for name in sorted(names):
        if name not in stats: bad.setdefault(name,[]).append('missing C++ binding')
    series={name:('_lod1','_lod2') for name in (
        'suit_power','suit_armor','suit_medical','suit_canopy','suit_supplychute',
        'suit_breaker_world','suit_surge_world','suit_prism_world','suit_vortex_world',
        'suit_loop_world','suit_loop_disc_world')}
    for name in sorted(names):
        if name.startswith(('avian_body','avian_arm','avian_tip','avian_feet')):
            series[name]=('_lod1',)
        if name.startswith('suit_runner_') and not name.endswith('_mid'):
            series[name]=('_mid',)
    for name,suffixes in series.items():
        last=np.inf
        for suffix in ('',*suffixes):
            current=name+suffix
            if current not in stats:
                bad.setdefault(current,[]).append('missing LOD')
                continue
            if stats[current][1]>=last: bad.setdefault(current,[]).append('LOD size')
            last=stats[current][1]
            if name == 'suit_loop_disc_world':
                vertices=read(FORGE/(current+'.rip'))[0]
                radius=np.hypot(vertices[:,0],vertices[:,1])
                if (radius.min()<.091 or not .217<radius.max()<.221
                        or np.abs(vertices[:,2]).max()>.024 or vertices[:,10].max()<3.):
                    bad.setdefault(current,[]).append('disc radius, thickness or light')
            elif name == 'suit_loop_world':
                vertices=read(FORGE/(current+'.rip'))[0]
                if not -.201<vertices[:,2].min()<-.193:
                    bad.setdefault(current,[]).append('loot pivot')
    if not stats: raise ValueError('No meshes found')
    print(f'{len(stats)} exports, {sum(n for n,t in stats.values()):,} vertices and {sum(t for n,t in stats.values()):,} triangles')
    for name,errors in bad.items(): print(name,', '.join(errors))
    return not bad


if __name__ == '__main__':
    raise SystemExit(0 if verify() else 1)
