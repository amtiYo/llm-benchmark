"""Small binary mesh writer shared by the Riptide offline art generators."""
from pathlib import Path
import struct
import math
import re

FORGE = Path(__file__).resolve().parents[1] / 'Content' / 'Forge'
HEADER = struct.Struct('<4sII')
VERT = struct.Struct('<12f4B')
TRI = struct.Struct('<III')

def write(name, vertices, triangles, folder=FORGE):
    """vertices is an iterable of 16-number tuples, triangles of 3-int tuples."""
    assert re.fullmatch('[a-z][a-z0-9_]*', name)
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    file = folder / (name+'.rip')
    tmp = file.with_suffix('.tmp')
    n = m = 0
    with tmp.open('wb') as fp:
        fp.write(HEADER.pack(b'RIP1',0,0))
        for vertex in vertices:
            if not all(map(math.isfinite, vertex)):
                raise ValueError(f'nonfinite vertex {vertex}')
            fp.write(VERT.pack(*vertex))
            n += 1
        for tri in triangles:
            assert max(tri)<n and min(tri)>=0
            fp.write(TRI.pack(*tri))
            m += 1
        assert n and m
        fp.seek(0)
        fp.write(HEADER.pack(b'RIP1',n,m))
    tmp.replace(file)
    return file
