"""Fresh fracture surfaces for moving masonry, wood slivers and torn sheet."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import ripmesh
def part(index,extents,tint,code):
 rng=np.random.default_rng(8149+index)
 p=rng.normal(size=(22,3))
 p/=np.linalg.norm(p,axis=1)[:,None]
 p*=np.array(extents)[None,:]*rng.uniform(.55,1,(len(p),1))
 hull=ConvexHull(p)
 vs=[];ts=[]
 for (a,b,c),eq in zip(hull.simplices,hull.equations):
  n=eq[:3]
  if np.dot(np.cross(p[b]-p[a],p[c]-p[a]),n)<0: b,c=c,b
  x=(p[b]-p[a]); x/=np.linalg.norm(x)
  y=np.cross(n,x)
  rgb=np.clip(rng.uniform(.72,1.08)*np.array(tint),0,255).astype(int)
  i=len(vs)
  for v in p[[a,b,c]]:
   vs.append((*v,*n,np.dot(v,x)*.8,np.dot(v,y)*.8,.72,.07,0.,code,*rgb,255))
  ts.append((i,i+1,i+2))
 ripmesh.write('vfx_chunk'+str(index),vs,ts)
part(0,(.64,.52,.46),(130,119,107),6)
part(1,(1.,.23,.29),(161,115,78),2)
part(2,(.77,.5,.18),(177,164,143),1)
part(3,(.58,.51,.27),(70,74,75),4)
