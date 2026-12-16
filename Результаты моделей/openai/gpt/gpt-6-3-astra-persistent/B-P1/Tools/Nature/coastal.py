"""Generate and validate the coastal tree, dune flower and windfall meshes.

Ordinary invocations write to Saved/Tests/Coastal. --publish installs the
selected sets after checking their packed geometry and projected transitions.
"""
import argparse
import struct
import sys
import numpy as np

sys.dont_write_bytecode = True
from coastal_base import (CACHE, TOOLS, FORGE, Mesh, read, records, write,
                          UP, vec, unit)
from coastal_trees import mangrove, pandanus
from coastal_strand import dune
from coastal_wood import wood

# Limits also declare how many mesh levels to write. A saved asset consists of
# the first level and the _lod1, _lod2, ... meshes with the same base name.
FAMILIES = {
    'mangrove':(mangrove,2,(18500,3370,525,145)),
    'pandanus':(pandanus,2,(16100,2500,615,170)),
    'dune':(dune,3,(1800,325,93)),
    'wood':(wood,2,(5400,800,230))
}
ANGLE_SET = ((.0,-1.,.04),(-1.,.09,.075),(.813,.85,.31),(-.54,-1.,.703),(.11,.02,1.))


def check(ok, path, label):
    if not ok:
        raise ValueError(f'{path.stem} failed {label}')


def packed(path,limit):
    """Check the final float32 positions, normals, texture keys and indices."""
    v,c,t = read(path)
    hard = path.stem.startswith('wild_')
    check(0<len(t)<=limit and 0<len(v)<65535,path,'geometry budget')
    check(np.max(t)<len(v) and len(np.unique(t))==len(v),path,'index integrity')
    check(np.isfinite(v).all(),path,'finite attributes')
    check(np.min(v[:,2])<0. and np.max(v[:,2])>.125,path,'ground contact')
    check(np.max(abs(v[:,:3]))<7.,path,'local space in metres')
    check(np.max(abs(np.linalg.norm(v[:,3:6],axis=1)-1.))<1.e-5,path,'unit normals')
    a,b,d = v[t,:3].transpose(1,0,2).astype(float)
    signed = (np.cross(b-a,d-a)*v[t,3:6].sum(1)).sum(1)
    check(np.min(signed)>1.e-11,path,'winding or face area')
    check(np.min(c)>0 and np.min(c[:,3])==255,path,'pigments')
    check(np.all((v[:,8]>.58)&(v[:,8]<.95)) and np.all(v[:,9]==0),path,'roughness and metal')
    check(v[:,10].min()>=0 and v[:,10].max()<=(0 if hard else 1),path,'wind and glow')
    key = v[:,11]
    check(np.isin(key,[2,8] if hard else [-1,2,3,4,7,8]).all(),path,'shader tile')
    check((key[t[:,:1]]==key[t]).all(),path,'per-face materials')
    if not hard:
        uv = v[(key>=0)&(key<8),6:8]
        check(np.all((uv>=0)&(uv<=1)),path,'leaf atlas bounds')
    return v,t


def atlas():
    buf = (TOOLS/'Surfaces'/'Generated'/'T_Leaves.bin').read_bytes()
    w,h = struct.unpack_from('<II',buf)
    if w!=2*h or h%2:
        raise ValueError('The foliage shader expects four columns and two rows.')
    return np.frombuffer(buf,np.uint8,offset=8).reshape((h,w,4))[:,:,3]


def silhouette(v,t,mask,axes,offset,scale,size):
    """Orthographic coverage using alpha-tested texels and half-pixel centres.

    The no-depth union is sufficient for a silhouette. Split the triangle
    bounds into batches to keep temporary buffers modest.
    """
    plane = np.zeros((size,size),bool)
    proj = (v[:,:3]@axes-offset)*scale+size*.5
    tri = proj[t]
    p,q,r = tri.transpose(1,0,2)
    a = q-p
    b = r-p
    det = a[:,0]*b[:,1]-a[:,1]*b[:,0]
    visible = np.abs(det)>1.e-10 if mask is not None else det>1.e-10
    lo = np.clip(np.ceil(tri.min(1)-.5),0,size).astype(np.int32)
    hi = np.clip(np.floor(tri.max(1)+.5),0,size).astype(np.int32)
    width = np.maximum(hi-lo,0)
    area = np.prod(width,1)*visible
    ids = np.flatnonzero(area)
    cuts = np.flatnonzero(np.diff(np.cumsum(area[ids])//80000))+1
    for faces in np.split(ids,cuts):
        if not len(faces):
            continue
        count = area[faces]
        idx = np.repeat(faces,count)
        local = np.arange(len(idx))-np.repeat(np.cumsum(count)-count,count)
        x = local%width[idx,0]+lo[idx,0]
        y = local//width[idx,0]+lo[idx,1]
        h,k = x+.5-p[idx,0],y+.5-p[idx,1]
        u = (h*b[idx,1]-k*b[idx,0])/det[idx]
        w = (k*a[idx,0]-h*a[idx,1])/det[idx]
        keep = (u>=0.)&(w>=0.)&((u+w)<=1.)
        w,u = w[keep],u[keep]
        corners = t[idx[keep]]
        weights = np.stack((1.-u-w,u,w),1)
        keep2 = (v[corners,2]*weights).sum(1)>=0.
        if mask is not None:
            tile = v[corners[:,0],11].astype(int)
            leaf = keep2&(tile>=0)&(tile<8)
            uv = np.sum(v[corners[leaf],6:8]*weights[leaf,:,None],axis=1)
            cell = mask.shape[0]//2
            s,tv = np.clip(np.floor(uv*cell),0,cell-1).astype(int).T
            tx,ty = tile[leaf]%4,tile[leaf]//4
            keep2[leaf] = mask[ty*cell+tv,tx*cell+s]>=85
        plane[y[keep][keep2],x[keep][keep2]] = True
    return plane


def transitions(levels,mask):
    """Quantify size, centre drift and overlap of adjacent LOD silhouettes."""
    size = 240
    stack = []
    for eye in ANGLE_SET:
        face = unit(vec(*eye))
        side = unit(np.cross(UP,face))
        axes = np.stack((side,np.cross(face,side)),axis=1)
        bounds = np.vstack([v[v[:,2]>=0,:3] for v,t in levels])@axes
        pivot = (bounds.min(0)+bounds.max(0))*.5
        scale = (size-6)/np.max(np.ptp(bounds,axis=0))
        front = None
        row = []
        for i,(v,t) in enumerate(levels):
            image = silhouette(v,t,mask,axes,pivot,scale,size)
            if i:
                factor = (2,4,12)[i-1]
                dim = size//factor
                def reduce(a):
                    return a.reshape(dim,factor,dim,factor).mean((1,3))
                pre,post = reduce(front),reduce(image)
                ratio = post.sum()/pre.sum()
                overlap = np.minimum(pre,post).sum()/np.maximum(pre,post).sum()
                drift = np.linalg.norm(np.argwhere(front).mean(0)-np.argwhere(image).mean(0))/size
                row.append([ratio,overlap,drift])
            front = image
        stack.append(row)
    return np.array(stack)


def check_transitions(path,levels,mask):
    stats = transitions(levels,mask)
    ratios = stats[:,:,0]
    med = np.median(ratios,axis=0)
    fmt = lambda x:' '.join(f'{v:5.2f}' for v in x)
    print(f'  area ratios  {fmt(med)}    range {ratios.min():.2f}–{ratios.max():.2f}    '
          f'overlap {fmt(np.median(stats[:,:,1],axis=0))}    drift {np.max(stats[:,:,2]):.1%}')
    check(np.all(np.isfinite(stats)),path,'screen-space measurement')
    check(np.min(med)>.74 and np.max(med)<1.32,path,'median projected size')
    check(np.min(ratios)>.57 and np.max(ratios)<1.52,path,'projected size by angle')
    check(np.min(stats[:,:,1])>.35,path,'silhouette overlap')
    check(np.max(stats[:,:,2])<.083,path,'centre of projected coverage')


def measure(mesh):
    print(f'  {mesh.counts}')
    if mesh.lod:
        return
    for label,groups in [('trunk',('trunk',)),('roots',('props','braces','roots','buttress','knees','rootlets')),
                         ('crown',('crown','spray','blade')),('body',('log',)),('branches',('leg','fork'))]:
        pts = mesh.source_points(*groups)
        if not len(pts):
            continue
        if label=='trunk':
            pts = pts[(pts[:,2]>=-.18)&(pts[:,2]<2.1)]
        mid = (pts.min(0)+pts.max(0))*.5
        half = np.ptp(pts,axis=0)*.5
        print(f'  {label}  mid {mid.round(2)}  half {half.round(2)}')


def build():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sets',nargs='*',help='mangrove pandanus dune wood')
    parser.add_argument('--samples',type=int,default=56,help='local occlusion samples')
    parser.add_argument('--stats',action='store_true',help='list triangle groups and bounds')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--publish',action='store_true',help='install validated binaries')
    mode.add_argument('--verify',action='store_true',help='test installed binaries without generating')
    mode.add_argument('--staged',action='store_true',help='test the cache without generating')
    args = parser.parse_args()
    if args.samples<0 or (args.publish and args.samples<32):
        parser.error('Use at least 32 occlusion samples to publish.')
    if any(x not in FAMILIES for x in args.sets):
        parser.error('Unknown family. Choose mangrove, pandanus, dune or wood.')
    if not args.verify:
        CACHE.mkdir(parents=True,exist_ok=True)
    leaves = atlas()
    install = []
    total = 0
    for family in dict.fromkeys(args.sets or FAMILIES):
        generate,n,budgets = FAMILIES[family]
        for kind in range(n):
            levels = []
            stem = ('wild_coast' if family=='wood' else 'leaf_coast')+family+str(kind)
            for lod,limit in enumerate(budgets):
                mesh = Mesh(stem,lod)
                path = (FORGE if args.verify else CACHE)/(mesh.name+'.rip')
                if not args.verify and not args.staged:
                    generate(mesh,kind)
                    if args.stats:
                        measure(mesh)
                    v,t = mesh.arrays(args.samples)
                    write(mesh.name,records(v),t,CACHE)
                v,t = packed(path,limit)
                if levels:
                    check(len(t)<len(levels[-1][1])*.5,path,'triangle reduction')
                levels.append((v,t))
                install.append(path)
                total += path.stat().st_size
            bounds = levels[0][0][:,:3]
            counts = '/'.join(str(len(t)) for v,t in levels)
            print(f'{stem}  {counts}  lo {bounds.min(0).round(2)}  hi {bounds.max(0).round(2)}')
            check_transitions(path,levels,None if family=='wood' else leaves)
    # Never leave half-written render data under Content/Forge.
    if args.publish:
        FORGE.mkdir(parents=True,exist_ok=True)
        for src in install:
            dst = FORGE/src.name
            raw = src.read_bytes()
            if not dst.is_file() or raw!=dst.read_bytes():
                tmp = src.with_suffix('.publish')
                tmp.write_bytes(raw)
                tmp.replace(dst)
            check(raw==dst.read_bytes(),dst,'published copy')
    state = 'installed' if args.publish else 'verified'
    print(f'{len(install)} files {state}, {total/1024**2:.2f} MiB')


if __name__=='__main__':
    build()
