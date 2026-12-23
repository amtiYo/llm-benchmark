"""Trajectory and contact tests for the soldier throwing form."""
from check import *
from motion import pose, key, cloud
from scipy.spatial import cKDTree
from functools import lru_cache
import numpy as np
@lru_cache(maxsize=42)
def tree(name):return cKDTree(cloud(name))
from math import *
STEPS=[.0,.121,.215,.33,.475,.52,.57,.60,.6199,.646,.705,.779,.89,1.]
def frame(n,short=0,**kw):
    d=dict(weapon=0,seed=1,aim=0,cast=n,short=short)
    d.update(kw)
    return state(**d)
def plotting():
    for k in (0,1):
        s=[frame(t,k,yaw=y,elev=e,span=h,target=p) for y,e,h,p in [(76,4,125,(12,2,139)),(6,13,142,(8,0,131)),(72,81,161,(21,0,121))] for t in STEPS]
        sheet('throw%d.png'%k,s,w=222,h=188,cols=7)
    s=[frame(t,k,yaw=y,elev=e,span=h,target=p,prone=1) for k in (0,1) for y,e,h,p in [(76,4,112,(39,2,46)),(7,8,121,(42,0,41)),(71,81,154,(43,0,41))] for t in [.0,.22,.35,.47,.57,.618,.71,.89]]
    sheet('throwFlat.png',s,w=207,h=175,cols=8)
    s=[frame(t,0,yaw=43,elev=5,span=136,target=(11,0,128),weapon=n) for n in range(8) for t in [.21,.47,.56,.61,.697]]
    sheet('throwW.png',s,w=218,h=194,cols=5)
def landmarks(s):
    d={}
    for n,p,R in pose(s[:37]): d[n]=(p,R)
    return d
def diagnose():
    for kind in (0,1):
        print('short',kind)
        for t in STEPS:
            d=landmarks(frame(t,kind))
            for n in d:
                if n.startswith('ManHead'):head=n
                if n.startswith(('ManToss','ManFlick','ManGloveR')):hand=n
            eye=d['Eye'][0]
            print('%.4f'%t,'wrist',(d[hand][0]-eye).round(1),'elbow',(d['ManSleeveR'][0]-eye).round(1),'item',(d['ArmFragLow'][0]-eye).round(1) if 'ArmFragLow' in d else '-')
def proximity():
    for flat in (0,1):
        print('Proximity',flat)
        for n in range(8):
            low=100;hit=0;high=-100;where=0
            near=0;clip=0
            for k in [0,1]:
                for t in np.linspace(.08,.824,29):
                    d=landmarks(frame(t,k,weapon=n,prone=flat))
                    def world(name):
                        p,R=d[name]
                        return cloud(name)@R.T+p
                    gun=next(i for i in d if i.startswith('Arm') and i!='ArmFragLow')
                    hat=next(i for i in d if i.startswith('ManHead'))
                    hand='ManTossR' if 'ManTossR' in d else 'ManFlickR'
                    body=next(i for i in d if i.startswith('ManVest'))
                    g=world(gun)
                    low=min(low,g[:,2].min())
                    if 'ArmFragLow' in d:
                        frag,rot=d['ArmFragLow']
                        centre=frag+rot@[0,0,-.8]
                        face=np.linalg.norm(world(hat)-centre,axis=1).min()
                        gap=np.linalg.norm(g-centre,axis=1).min()
                        if face<7:near+=1
                        if gap<5:clip+=1
                    p,R=d[gun]
                    points=(world(body)[::5]-p)@R
                    dist=tree(gun).query(points,k=1,distance_upper_bound=2.1)[0]
                    q=(dist<2.).mean()
                    if q>high:high=q;where=(k,round(float(t),3))
            print(n,'nearest ground',round(float(low),2),'head',near,'item',clip,'carrier',round(float(high),3),where)
if __name__=='__main__':
    for op in sys.argv[1:]:
        {'plot':plotting,'diagnose':diagnose,'proximity':proximity}[op]()
