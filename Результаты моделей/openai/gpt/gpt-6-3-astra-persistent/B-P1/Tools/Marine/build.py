"""Generate and validate the original marine meshes and their pose bindings."""
import argparse
import importlib
from pathlib import Path
import re
import sys

sys.dont_write_bytecode=True
from surface import CACHE, FORGE, PROJECT
from verify import inspect, read


GROUPS={
    'whale': {name:4 for name in ('humpback','calf','peduncle','stock','flukes','flipper_l','flipper_r')},
    'fish': {**{f'fish{i}{part}':3 for i in range(4) for part in ('','_tail')},
             **{f'shoal{i}':1 for i in range(4)}},
    'reef': {**{f'coral{i}':4 for i in range(4)}, **{f'kelp{i}':4 for i in range(2)}},
}


def verify(folder,groups):
    header=(PROJECT/'Source'/'Riptide'/'MarinePoses.h').read_text()
    bindings=set(re.findall(r'TEXT\("marine_([a-z0-9_]+)"\)',header))
    available={s for group in GROUPS.values() for s in group}
    if bindings!=available:
        raise ValueError(f'Native mesh name mismatch {bindings^available}')
    count=0
    size=0
    for group in groups:
        for name,levels in GROUPS[group].items():
            earlier=10**9
            for lod in range(levels):
                suffix=f'_lod{lod}' if lod else ''
                path=Path(folder)/f'marine_{name}{suffix}.rip'
                nv,nt,errors=inspect(path)
                if errors or nt>=earlier:
                    raise ValueError(f'{path.name} has {errors or "non-decreasing detail"}')
                if nv>65535: raise ValueError(f'{path.name} exceeds 16-bit index range')
                earlier=nt
                size+=path.stat().st_size
                count+=1
                if lod==0 and group=='reef':
                    v=read(path)[0][:,:3]
                    print(name, 'bounds',v.min(0).round(3), v.max(0).round(3))
    print(f'Validated {count} originals at {size/(1024**2):.2f} MiB in {folder.relative_to(PROJECT)}')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('groups',nargs='*',metavar='group',help=' | '.join(GROUPS))
    parser.add_argument('--stage',action='store_true',help='write diagnostic copies to Saved/Tests/Marine')
    parser.add_argument('--check',action='store_true',help='check existing outputs')
    parser.add_argument('--samples',type=int,default=48)
    args=parser.parse_args()
    groups=dict.fromkeys(args.groups) or GROUPS
    if set(groups)-set(GROUPS):parser.error('choose from '+', '.join(GROUPS))
    if args.samples<0:parser.error('baked occlusion samples must be nonnegative')
    if not args.check:
        for name in groups:
            importlib.import_module(name).build(stage=args.stage,samples=args.samples)
    verify(CACHE if args.stage else FORGE,groups)


if __name__=='__main__':
    main()
