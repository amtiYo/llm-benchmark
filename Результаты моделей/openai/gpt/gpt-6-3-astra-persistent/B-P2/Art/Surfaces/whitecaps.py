"""Tiling salt foam field. Ribbons of trapped air along the ridges of
warped eddies and a sparse layer of bubbles at short range."""
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from prepare import save

def create(n=1024):
    rng=np.random.default_rng(34944)
    def norm(a):
        return (a-a.mean())/max(1e-5,a.std())
    def cloud(scale):
        m=int(n/scale)
        a=norm(rng.normal(size=(m,m)))
        return norm(nd.zoom(a,n/m,order=3,mode='grid-wrap',grid_mode=True))
    y,x=np.indices((n,n))
    def stir():
        return cloud(196)*39+cloud(64)*17+cloud(25)*7.4+cloud(8)*2.8+cloud(2)*1.62
    u,v=x+stir(),y+stir()
    def ribbon(r,s):
        centers=rng.random((int((n/r)**2),2))*n
        points=np.stack((u.ravel(),v.ravel()),axis=1)%n
        dist,idx=cKDTree(centers,boxsize=n).query(points,k=2,workers=2)
        q=(dist[:,1]-dist[:,0])/r
        return np.exp(-q.reshape((n,n))**1.32*s)
    def curve(a): return np.clip(.5+a*.21,0,1)
    def advect(a):return nd.map_coordinates(a,[v,u],order=1,mode='grid-wrap')
    body=advect(.45*cloud(192)+.6*cloud(72)+.47*cloud(22))+.22*cloud(7)+.27*cloud(2)
    lace=ribbon(97,10)*.84+ribbon(31,16)*.48+.11*cloud(1)
    bubbles=curve(cloud(4)*.43+cloud(1)*.86)
    rip=curve(norm(advect(cloud(35)*.6+cloud(9)*.54)+.22*cloud(2)))
    save("Whitecaps_P",255*np.stack((curve(body),lace,bubbles,rip),axis=-1))
if __name__=="__main__": create()

