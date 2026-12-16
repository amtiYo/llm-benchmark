"""Build the island architecture models, their collision metadata and hand-authored LODs.

Run .venv/bin/python Tools/Towns/build.py or append a subset of prefab names.
The Blender previewer and this generator are offline tools. They are never run by UE.
"""
from __future__ import annotations

import argparse
import filecmp
import json
import os
import subprocess
import time
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from forge import *
import props
import homes
import industry
import landmarks
import street
import market
import residence
import harbor
import crossing
import arch
import ruins
import hotel
import resort
import pavement
import fallen
import verge
import merchant
import transit
import cycles
import highline
import departures
import airside
import crossroads
import service
import saloon
import calciner
import spring
import transfer
import powerhouse
import generator
import separator
from volta import WORKS_LAYOUT
import postal
import tidehouse
import miga
import traces
from quarter import PLOTS
import folio
import passage
import packing
from civic import PLOTS as CIVIC_PLOTS
import summit
import parabola
import cyclone
import radiosonde
import sensors
from climate import PLOTS as WEATHER_PLOTS

# All sizes in metres. The pier extends forward from the shore at its origin.
KIT = {
    'chest': ([1.05,.60,.59],props),
    'crate': ([1.32,1.12,1.23],props),
    'barrier': ([3,.72,1.16],props),
    'container': ([6.1,2.44,2.59],props),
    'container_red': ([6.1,2.44,2.59],props),
    'pier': ([32,6,2],props),
    'rubble': ([5,4,1.1],props),
    'villa': ([11,14,7],homes),
    'cabana': ([9,10,5.5],homes),
    'cantina': ([11,15,7],homes),
    'clinic': ([12,16,6.5],industry),
    'depot': ([13,17,8],industry),
    'hangar': ([20,24,11],industry),
    'relay': ([11,11,22],industry),
    'lighthouse': ([10,10,28],landmarks),
    'crane': ([17,11,24],landmarks),
    'observatory': ([26,26,27],landmarks),
    'turbine': ([11,7,67],landmarks),
    'rotor': ([5,58,58],landmarks),
    'pole': ([1.3,3.2,9.3],street),
    'wires': ([12,2.4,1],street),
    'lamp': ([2.5,1.2,5.9],street),
    'bollard': ([.74,.74,.96],street),
    'garden': ([1.65,4.6,2.4],street),
    'seawall': ([.8,4,1.15],street),
    'shade': ([3.8,5.9,4.2],market),
    'stall': ([2.8,4.4,3.3],market),
    'kiosk': ([3.1,3.8,3.5],market),
    'skiff': ([6.8,2.6,3.9],harbor),
    'casita': ([11,14,8.5],residence),
    'bridge': ([16,8.8,1.15],crossing),
    'span': ([16,9.6,8.7],crossing),
    'arch': ([84,34,40],arch),
    'ruin_wall': ([4,6,1.8],ruins),
    'ruin_door': ([4,6,1.8],ruins),
    'ruin_truss': ([4,6,1.8],ruins),
    'ruin_slab': ([4,6,1.0],ruins),
    'hotel': ([26,42,21],hotel),
    'pool': ([14,24,4.5],resort),
    'pavilion': ([8,9,5.8],resort),
    **{key: ([2.4,5,.18],pavement) for key in pavement.WALKS},
    'apron': ([4.8,3.6,.1],pavement),
    'litter': ([1.3,3.1,.19],fallen),
    'fronds': ([1.5,3.2,.26],fallen),
    'thicket': ([1.7,3.7,1.2],verge),
    'vines': ([1.2,3.9,3.55],verge),
    'fence': ([1.4,5,1.8],verge),
    'cafe': ([4.3,5.8,3.5],merchant),
    'pennants': ([19,.84,1.7],merchant),
    'shelter': ([2.5,5.8,3.8],transit),
    'bikes': ([2.2,3.3,1.8],cycles),
    'pylon': ([2.5,8.2,30],crossing),
    'tower': ([18,16,30],highline),
    'terminal': ([14,18,8],departures),
    'mast': ([1.4,1.4,8],airside),
    'sock': ([7.6,1.4,1.5],airside),
    'beacon': ([2.4,1.2,1.1],airside),
    'lights': ([1.4,1.8,1.2],airside),
    'tug': ([3.4,1.8,2],service),
    'cart': ([3.4,1.8,2],service),
    'sedan': ([4.8,2.1,1.7],saloon),
    'give_way': ([.5,1.5,2.9],crossroads),
    'turn': ([.5,1.6,3],crossroads),
    'turn_left': ([.5,1.6,3],crossroads),
    'guide_air': ([.5,3.8,3.35],crossroads),
    'guide_air_left': ([.5,3.8,3.35],crossroads),
    'guide_port': ([.5,3.8,3.35],crossroads),
    'guide_port_left': ([.5,3.8,3.35],crossroads),
    'stack': (WORKS_LAYOUT['stack'][2],calciner),
    'vent': (WORKS_LAYOUT['vent'][2],spring),
    'conduit': (WORKS_LAYOUT['conduit'][2],transfer),
    'dynamo': (WORKS_LAYOUT['dynamo'][2],powerhouse),
    'flywheel': (WORKS_LAYOUT['flywheel'][2],generator),
    'wellhead': (WORKS_LAYOUT['wellhead'][2],separator),
    'post': (PLOTS['post'],postal),
    'fisher': (PLOTS['fisher'],tidehouse),
    'bakery': (PLOTS['bakery'],miga),
    'dress_clinic': (PLOTS['dress_clinic'],traces),
    'dress_cabana': (PLOTS['dress_cabana'],traces),
    'dress_villa': (PLOTS['dress_villa'],traces),
    'library': (CIVIC_PLOTS['library'],folio),
    'ferry': (CIVIC_PLOTS['ferry'],passage),
    'citrus': (CIVIC_PLOTS['citrus'],packing),
    'apex': (WEATHER_PLOTS['apex'],summit),
    'radar': (WEATHER_PLOTS['radar'],parabola),
    'forecast': (WEATHER_PLOTS['forecast'],cyclone),
    'sonde': (WEATHER_PLOTS['sonde'],radiosonde),
    'aerostat': (WEATHER_PLOTS['aerostat'],radiosonde),
    'gauge': (WEATHER_PLOTS['gauge'],sensors),
    'cups': (WEATHER_PLOTS['cups'],sensors),
}
LAYOUT = ripmesh.FORGE/'town_layout.json'
BAKER = TEMP/'bake'

def compile_baker():
    cpp=HERE/'bake.cpp'
    if not BAKER.is_file() or BAKER.stat().st_mtime < cpp.stat().st_mtime:
        subprocess.run(['clang++','-O3','-std=c++20',str(cpp),'-o',str(BAKER)],check=True,
                       env={**os.environ,'TMPDIR':str(TEMP)})

def center_charts(piece):
    """Keep texture detail intact when the UE importer packs UVs into float16.

    Independent islands can shift by whole repeats without changing the sampled
    image. A tiny bevel on a tower otherwise collapses to a single texel as its
    coordinate magnitude approaches the height of the roof.
    """
    uv=np.asarray([v[6:8] for v in piece.vertex],dtype=np.float64)
    n=len(uv)
    triangles=np.asarray(piece.tri,dtype=np.int32)
    edges=coo_matrix((np.ones(triangles.size,dtype=np.int8),
                     (triangles.ravel(),triangles[:,[1,2,0]].ravel())),shape=(n,n))
    charts,labels=connected_components(edges,directed=False)
    lo=np.full((charts,2),np.inf)
    hi=np.full((charts,2),-np.inf)
    np.minimum.at(lo,labels,uv)
    np.maximum.at(hi,labels,uv)
    center=(lo+hi)*.5
    output=uv-np.round(center[labels])
    def bad_coords(coords):
        packed=coords.astype(np.float32).astype(np.float16).astype(np.float32)[triangles]
        a=packed[:,1]-packed[:,0]
        b=packed[:,2]-packed[:,0]
        return abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])<1.e-11
    bad=bad_coords(output)
    if bad.any():
        ids=np.unique(labels[triangles[bad]])
        mask=np.isin(labels,ids)
        output[mask]=uv[mask]-center[labels[mask]]
    piece.vertex=[(*v[:6],float(p[0]),float(p[1]),*v[8:]) for p,v in zip(output,piece.vertex)]
    # Hairline corners can still collapse on the most acute triangles. Give
    # those isolated elements their own local coordinate origin.
    for tri in np.flatnonzero(bad_coords(output)):
        terms=[]
        first=output[triangles[tri,0]]
        for k in triangles[tri]:
            p=output[k]-first
            v=piece.vertex[k]
            terms.append(len(piece.vertex))
            piece.vertex.append((*v[:6],float(p[0]),float(p[1]),*v[8:]))
        piece.tri[tri]=tuple(terms)

def check(piece):
    data = np.array(piece.vertex,dtype=np.float32)
    assert len(data) and np.isfinite(data).all(), piece.name
    assert np.abs(np.linalg.norm(data[:,3:6],axis=1)-1.).max()<.0001, piece.name
    v = data[np.array(piece.tri)]
    u = v[:,1,:]-v[:,0,:]
    w = v[:,2,:]-v[:,0,:]
    n = np.cross(u[:,:3],w[:,:3])
    area=np.linalg.norm(n,axis=1)
    if area.min()<1.e-10:
        index=area.argmin()
        raise ValueError(f'{piece.name}: degenerate triangle {index}\n{v[index,:,:3]}')
    align=(n*v[:,:,3:6].mean(axis=1)).sum(axis=1)/area
    if align.min()<.12:
        index=align.argmin()
        raise ValueError(f'{piece.name}: normal/winding error {index} dot {align[index]:.4f}\n{v[index,:,:6]}')
    if not ((data[:,8:10]>=0) & (data[:,8:10]<=1)).all():
        raise ValueError(f'{piece.name}: material outside physical range')
    uvdet=abs(u[:,6]*w[:,7]-w[:,6]*u[:,7])
    if uvdet.min()<1.e-10:
        index=uvdet.argmin()
        raise ValueError(f'{piece.name}: degenerate UVs {index}\n{v[index,:,:8]}')

def build_prefab(name,fast=False,destdir=ripmesh.FORGE):
    size,source=KIT[name]
    model=getattr(source,name)
    summary={}
    totals=[]
    kb=0
    start=time.monotonic()
    files=[]
    for lod in range(3):
        g=Model(name,size,lod)
        model(g)
        if lod==0:
            summary=g.summary()
        elif [p.name for p in g.pieces]!=[p['mesh'] for p in summary['parts']]:
            raise ValueError(f'Part mismatch for {name} at LOD {lod}')
        batch=[]
        for piece in g.pieces:
            center_charts(piece)
            check(piece)
            dest=piece.name+('_lod'+str(lod) if lod else '')
            path=ripmesh.write(dest,piece.vertex,piece.tri,TEMP)
            batch.append(path)
            kb+=path.stat().st_size/1024
        totals.append(sum(len(p.tri) for p in g.pieces))
        samples=[12,8,6][lod] if fast else [48,24,16][lod]
        ground=-31 if name in ('rotor','wires','pennants','skiff','bridge','span','pylon','arch','sock','beacon','flywheel','conduit') else -2.3 if name=='pier' else 0
        subprocess.run([str(BAKER),str(samples),str(ground),*map(str,batch)],check=True)
        files.extend(batch)
    print(f'{name:17s} {len(summary["parts"]):2d} pieces {totals[0]:6d} / {totals[1]:5d} / {totals[2]:5d} tris {int(kb):5d} KiB in {time.monotonic()-start:4.1f}s',flush=True)
    for path in files:
        dest=destdir/path.name
        if dest.exists() and filecmp.cmp(path,dest,shallow=False):
            path.unlink()
        else:
            path.replace(dest)
    return summary

def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('names',nargs='*')
    ap.add_argument('--fast',action='store_true',help='Use fewer ambient occlusion rays for previews')
    ap.add_argument('--staging',action='store_true',help='Render previews without touching the runtime sources')
    args=ap.parse_args()
    TEMP.mkdir(parents=True,exist_ok=True)
    target=TEMP/'Staging' if args.staging else ripmesh.FORGE
    manifest=target/LAYOUT.name
    target.mkdir(parents=True,exist_ok=True)
    compile_baker()
    names=args.names or list(KIT)
    layout=json.loads(manifest.read_text()) if manifest.exists() else {}
    for key in names:
        summary=build_prefab(key,args.fast,target)
        if key not in ('rotor','wires'):
            layout[key]=summary
        f=TEMP/LAYOUT.name
        f.write_text(json.dumps(layout,indent=2,sort_keys=True)+'\n')
        if manifest.exists() and filecmp.cmp(f,manifest,shallow=False):
            f.unlink()
        else:
            f.replace(manifest)

if __name__=='__main__':
    run()
