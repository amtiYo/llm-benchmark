"""Cairn 74 periscope, magnified sight, footprint and ground contact tests."""
from tank_core import *
from sight_test import ray
from functools import cache

@cache
def verts(name):
    data=(DEST/('Mot'+name+'.bwm')).read_bytes()
    sig,n,nt=struct.unpack_from('<4sII',data)
    assert sig==b'BWM1'
    return np.frombuffer(data,dtype=DTYPE,offset=12,count=n)['p'].astype(float)

def planted():
    for low in (False,True):
        for i in range(63):
            items=pose(travel=17.33*(i-31),course=97.11*i,low=low,damaged=i%2==1)[-1]
            body=np.vstack([verts(tag)@np.asarray(b)+np.asarray(loc) for tag,loc,b,_ in items])
            assert body[:,2].min()>-1.6
            ground=body[body[:,2]<=.12]
            for s,t in corners:
                contact=ground[(ground[:,0]*s>176.) & (ground[:,1]*t>106.)]
                assert len(contact)>1
            tips=body[(body[:,0]>590.)]
            assert .01>abs(tips[:,0].max()-678.)
    print('126 planted hull checks across signed travel, course and both LODs.')

def clearance():
    directions=((0,0),(-2,0),(2,0),(0,-2),(0,2),(2,2),(-2,2),(2,-2),(-2,-2))
    hits=[];samples=0
    for yaw in range(-180,180,30):
        for i,elev in enumerate((-10.,-8.,-3.,0.,5.,12.,16.,22.)):
            for optic in (False,True):
                p=pose(yaw=yaw,pitch=elev,inside=not optic,fire=(i%2),damaged=(i%4==0))
                for y,z in directions:
                    distance,tag=ray(p,optic,y,z);samples+=1
                    if tag:hits.append((yaw,elev,optic,y,z,round(distance,3),tag))
    print(samples,'sight rays tested. Obstructions',len(hits),hits[:5])
    assert not hits

def wreck():
    for tag in ('TankWreck','TankWreckLow'):
        body=verts(tag)
        assert body[:,2].min()>-2.1
        assert body[:,2].max()<365.
        ground=body[body[:,2]<=2.6]
        for s,t in corners:
            contact=ground[(ground[:,0]*s>158.) & (ground[:,1]*t>108.)]
            assert len(contact)>1,(tag,s,t,len(contact))
        print(tag,'bounds',body.min(axis=0).round(2),body.max(axis=0).round(2))

if __name__=='__main__':
    planted();clearance();wreck()
