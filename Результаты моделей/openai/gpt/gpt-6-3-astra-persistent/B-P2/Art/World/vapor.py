"""Inward ellipsoid shell and periodic noise volume with packed adjacent Z slices."""
from mesh import *
from scipy.ndimage import gaussian_filter
from PIL import Image

# The material marches a bounded interval once, on the back of the hull.
m=Mesh()
def polar(k,j):
    a=pi*(j/12-.5)
    return Z*sin(a)+horizontal(k*pi/12)*cos(a)
for j in range(12):
    for k in range(24):
        ring=[(k,j),(k,j+1),(k+1,j+1),(k+1,j)]
        points=[polar(*p) for p in ring]
        m.face(points,n=-vec(points),uv=vec(ring)*.042)
m.save('VaporHull')

rng=np.random.default_rng(81515)
def norm(a):
    return (a-a.mean())/a.std()
def cloud(octaves):
    a=0
    for sigma,weight in octaves:
        b=gaussian_filter(rng.normal(size=(64,)*3),sigma,mode='wrap')
        a=a+norm(b)*weight
    return norm(a)
base=cloud([(5.04,1.1),(2.62,.65),(1.4,.43),(.52,.177)])
wisp=cloud([(2.05,.95),(1,.51),(.46,.29)])
rgba=np.stack((base,np.roll(base,-1,axis=0),wisp,np.roll(wisp,-1,axis=0)),axis=-1)
rgba=np.clip(127.5+rgba*51,0,255).round().astype(np.uint8)
rgba=np.pad(rgba,((0,0),(2,2),(2,2),(0,0)),mode='wrap')
tiles=rgba.reshape(8,8,68,68,4).transpose(0,2,1,3,4).reshape(544,544,4)
Image.fromarray(tiles).save(root/'Art/Surfaces/Ready/Vapour_P.png')
