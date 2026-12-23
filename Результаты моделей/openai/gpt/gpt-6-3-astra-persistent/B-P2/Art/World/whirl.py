"""Low-overdraw circular translucent disc for fast rotating systems."""
from mesh import *
def disc(name,radius):
    m=Mesh()
    for i in range(40):
        a,b=i*tau/40,(i+1)*tau/40
        q=[(0.,0.),(cos(a),sin(a)),(cos(b),sin(b))]
        m.face([Y*(radius*u)+Z*(radius*v) for u,v in q],n=X,uv=[(.5+u*.5,.5-v*.5) for u,v in q])
    m.save(name)
if __name__=="__main__":
    disc("PropSweep",142.5)
