"""Bake four periodic turbulence fields for the sea squall material.

Grid coordinates and seed are fixed. Every filter wraps at the volume
boundary, so rotating, advecting and stretching the field has no seam.
"""
from pathlib import Path
import struct
import numpy as np
from scipy import spatial
from scipy.fft import fftfreq, rfftfreq, rfftn, irfftn

side = 96
rng = np.random.default_rng(907136)
here = Path(__file__).parent
sample = np.arange(side, dtype=np.float32) / side
z, y, x = np.meshgrid(sample, sample, sample, indexing="ij")
k, h = fftfreq(side).astype('f') * side, rfftfreq(side).astype('f') * side
frequency = np.sqrt(k[:,None,None]**2 + k[None,:,None]**2 + h[None,None,:]**2)

def fnoise(low, high, rough=1.84):
    base = rng.standard_normal((side,side,side),dtype='f')
    power = (frequency**2 + low**2)**(-.5 * rough) * np.exp(-(frequency/high)**4)
    base = irfftn(rfftn(base)*power)
    return (base - base.mean())/base.std()

def warp(coords, amount):
    return [np.mod(axis + amount*fnoise(1.13,9.7),1.) for axis in coords]

def billow(cells, where):
    seeds=(np.mgrid[:cells,:cells,:cells]+rng.uniform(.06,.94,(3,cells,cells,cells)))/cells
    index=spatial.cKDTree(seeds.reshape(3,-1).T,boxsize=1.)
    distance=index.query(np.stack(where,axis=-1),k=1,workers=2)[0]
    return np.clip(1.-distance*cells,0.,1.).astype('f')

def normalize(field, contrast=.17):
    return np.clip(.5+(field-field.mean())*contrast/field.std(),0.,1.)

flow = warp((z,y,x),.043)
base = fnoise(1.42,23.1)
cell = .64*billow(4,flow) + .36*billow(9,flow)
flame = fnoise(5.1,39.,1.62)
rift = .49*billow(13,flow) + .51*billow(22,(z,y,x))
front = normalize(.48*normalize(base)+.52*normalize(cell),.181)
filament = normalize(flame*.13+rift*.54)
curtains = normalize(.59*base+.31*fnoise(2.6,33.)+cell*.77)
erosion = normalize(.5*np.abs(fnoise(2.6,29.))+.26*np.abs(flame)+.42*rift)
atlas=np.stack((curtains,filament,front,erosion),axis=-1)
pixels=np.uint8(np.rint(atlas*255.))
out=here/'Generated'/'T_Vortex.bin'
out.write_bytes(struct.pack('<III',side,side,side)+pixels.tobytes())
print('Volume',side**3,'samples',out.stat().st_size,'bytes',pixels.mean(axis=(0,1,2)))
