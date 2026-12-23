"""Regenerate, settle and validate all Breakwater destruction elements."""
from fracture import *
from piles import PILES
from chunks import CHUNKS,models,centroid
from check import measure
from PIL import Image
import argparse

def path(name,j=0):
    return (LOD if j else OUT)/('Rubble'+name+('_1' if j else '')+'.bwm')

def export(name,L,folder,ao):
    raw=folder/(name+'.raw')
    tri=L.write(raw)
    target=path(name,L.level)
    if ao:
        dest=folder/(name+'.ao')
        subprocess.run([str(PEOPLE/'bake'),str(raw),str(dest),str(L.radius),
                        str(L.strength*(.82 if L.low else 1)),str(86 if L.hi else 48)],
                        check=True,stdout=subprocess.DEVNULL)
        raw=dest
    if not target.is_file() or raw.read_bytes()!=target.read_bytes():
        os.replace(raw,target)
    return tri

def emit():
    with Image.open(OUT/'Rubble.png') as im:
        assert im.size==(2048,2048)
        im.verify()
    header='''#pragma once
// Original 3D debris in centimeters. Include after the EStuff declaration.
// Pile origins lie on the ground. Loose pieces turn about their centroid.
namespace BWRubble
{
    struct FDebris
    {
        const TCHAR* Name;
        FVector Size;
        EStuff Surface;
        float Radius;
    };
'''
    rows=['# Breakwater rubble catalog','',
        'Each name uses the shared `Rubble.png` material. All dimensions are in centimeters. The radius encloses the horizontal footprint for piles and the full fragment for loose pieces.']
    counts=[0,0]
    for loose,items,label in [(False,PILES,'Pile'),(True,CHUNKS,'Chunk')]:
        header+=f'    constexpr int {label}Count={len(items)};\n    inline const FDebris {label}s[{label}Count]={{\n'
        rows.extend(['','## '+('Loose pieces centered at their centroid' if loose else 'Piles with base at ground level'),'',
            '| Index | Name | Surface | X | Y | Z | Radius | Close triangles | LOD1 triangles |',
            '| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |'])
        for index,(name,material,fn) in enumerate(items):
            high,lo,hi=measure(path(name))
            low,lodMin,lodMax=measure(path(name,1))
            dim=hi-lo
            r,f=load(path(name))
            q=r['pos']
            if loose:
                assert np.linalg.norm(centroid(r,f))<.003,(name,centroid(r,f))
                assert max(dim)<=55 and max(dim)>=10 and high<=180,(name,dim,high)
            else:
                assert abs(float(lo[2]))<.01 and np.abs((lo+hi)[:2]).max()<.01,(name,lo,hi)
                assert 30<=dim[2]<=65 and 250<=max(dim)<=400 and 1000<=high<=3000,(name,dim,high)
                assert lodMin[2]>=-.01 and abs(lodMax[2]-hi[2])<8,(name,lodMin,lodMax)
                q=q[:,:2]
            assert low<high,(name,low,high)
            radius=np.ceil(np.linalg.norm(q,axis=1).max()*10)/10
            dims=','.join(f'{item:.2f}' for item in dim)
            header+=f'        {{TEXT("Rubble{name}"),FVector({dims}),EStuff::{material},{radius:.1f}f}},\n'
            rows.append(f'| {index} | Rubble{name} | {material} | {dim[0]:.1f} | {dim[1]:.1f} | {dim[2]:.1f} | {radius:.1f} | {high} | {low} |')
            counts[0]+=high;counts[1]+=low
            print(f'Rubble{name:12s} ({dims}) {high} / {low}')
        header+='    };\n'
    header+='}\n'
    for fn,text in [('Rubble.inl',header),('catalog.md','\n'.join(rows)+'\n')]:
        target=ART/fn
        if not target.is_file() or text!=target.read_text():
            temp=target.with_suffix('.next')
            temp.write_text(text);temp.replace(target)
    print(f'Confirmed {len(PILES)} piles, {len(CHUNKS)} chunks, triangles {counts[0]} / {counts[1]}.')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('names',nargs='*')
    parser.add_argument('--no-ao',action='store_true')
    parser.add_argument('--atlas',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    if args.atlas:surfaces.generate()
    if not args.check:
        known={k for k,t,fn in PILES+CHUNKS}
        names=set(args.names) if args.names else known
        assert names.issubset(known),names-known
        if not (PEOPLE/'bake').exists():subprocess.run([str(PEOPLE/'compile.sh')],check=True)
        with tempfile.TemporaryDirectory(dir=ART) as tmp:
            for index,(name,material,fn) in enumerate(PILES+CHUNKS):
                if name not in names:continue
                levels=fn() if index<len(PILES) else models(name,fn)
                for L in levels:export(name,L,Path(tmp),not args.no_ao)
    emit()

if __name__=='__main__':main()
