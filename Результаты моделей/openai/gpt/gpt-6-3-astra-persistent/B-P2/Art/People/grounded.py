"""Offline lower body, grip, prone and melee contact reviews using the production rig."""
from check import *
from motion import geometry,cloud,pose,key
import numpy as np
from scipy.spatial.transform import Rotation
from functools import partial
from os import environ
from math import *
environ['MAN_LANDMARKS']='1'
def inspect(**kw):
    dct={}
    for n,p,R in pose(state(**kw)[:37]):
        line='%-17s %6.1f %6.1f %6.1f  '%(n,*p)
        dct[n]=(p,R)
        if (MODELS/(n+'.bwm')).exists():
            vertices=cloud(n)@R.T+p
            line+='    ground %6.2f    peak %6.2f'%(vertices[:,2].min(),vertices[:,2].max())
        print(line)
    return dct

def label(group):
    if group=='legs':
        def ease(x):
            f=max(0,min(1,x))
            return f*f*(3-2*f)
        states=[]
        for c,p,t,v in [(0,0,0,0),(0,0,0,530),(1,0,0,0),(1,0,.4,473),(1,.5,0,0),(1,1,0,71)]:
            for a in [41,58,71,81]:
                k=ease(t/.281)-ease((t-.701)/.299)
                setback=(43-12*c)*ease((a-30)/51)*(1-p)
                eye=(58*p+setback,4*p,((163-58*c)*(1-k)+86*k)*(1-p)+47*p)
                states.append(state(crouch=c,pitch=-a,aim=.05,forward=v,phase=t*17+2.4,prone=p,slide=t,crawl=int(v>0),low=3,yaw=180,elev=a,span=95,target=eye))
        sheet('legs.png',states,w=314,h=195,cols=4)
    elif group=='contacts':
        for kw in [dict(prone=1),dict(prone=1,crawl=1,aim=.2,phase=1.5,forward=105),dict(slide=.5,forward=490,aim=0),dict(bash=.34,aim=0),dict(wall=1,aim=0)]:
            print('\n',kw)
            inspect(**kw)
    elif group=='burrow':
        states=[state(yaw=angle,elev=e,span=span,target=(15,0,35),prone=1,aim=aim,weapon=n) for angle,e,span,aim in [(-83,5,146,1),(83,5,146,0),(0,7,118,1),(-53,42,158,1)] for n in range(8)]
        sheet('burrow.png',states,w=370,h=161,cols=4)
    elif group=='belly':
        states=[state(yaw=angle,elev=e,span=span,target=(15,0,32),prone=1,crawl=1,aim=0,forward=83,phase=pi*i/4) for angle,e,span in [(-83,5,126),(83,5,126),(0,83,145)] for i in range(8)]
        sheet('belly.png',states,w=342,h=157,cols=4)
    elif group=='settle':
        states=[state(yaw=angle,elev=e,span=span,target=(8,0,89),prone=k/7,crouch=duck,aim=.24) for angle,e,span,duck in [(70,8,207,0),(0,4,207,0),(70,8,207,1)] for k in range(8)]
        sheet('settle.png',states,w=283,h=231,cols=4)
    elif group=='slide':
        states=[state(yaw=angle,elev=e,span=span,target=(11,0,81),forward=630-478*k/9,phase=3.12+k*.43,slide=k/9,aim=aim) for angle,e,span,aim in [(-85,8,212,1),(85,8,212,0),(0,7,212,0),(25,57,208,.51)] for k in range(10)]
        sheet('slide.png',states,w=247,h=232,cols=5)
    elif group=='bash':
        states=[state(yaw=angle,elev=e,span=span,target=(26,0,139),bash=t,aim=0,contact=confirm) for angle,e,span,confirm in [(-85,8,101,0),(85,8,101,0),(0,7,101,0),(25,79,148,1)] for t in (0,.12,.19,.27,.34,.394,.43,.59,.72,.87)]
        sheet('bash.png',states,w=275,h=198,cols=5)
    elif group=='wall':
        states=[state(yaw=angle,elev=e,span=span,target=(25,0,134),wall=t,aim=0,weapon=g) for g in [0,4,7] for angle,e,span in [(-85,8,122),(0,7,125),(25,79,152)] for t in (0,.17,.46,.81,1)]
        sheet('wall.png',states,w=253,h=184,cols=5)
    elif group=='release':
        states=[state(yaw=angle,elev=e,span=span,target=(14,0,42),prone=1,reload=t,weapon=g) for g in [0,3,7] for angle,e,span in [(-85,8,120),(0,7,129)] for t in (0,.17,.29,.45,.61,.8)]
        sheet('release.png',states,w=235,h=167,cols=6)
    elif group=='far':
        states=[state(yaw=70,elev=17,span=167,target=(14,0,48),prone=int(i<3),slide=.41 if i==3 else 0,crawl=int(0<i<3),forward=f,aim=a,phase=p,weapon=g,low=level)
                for g in [0,6,7] for level in [0,1,2] for i,(f,a,p) in enumerate([(0,1,.31),(75,0,1.3),(75,0,4.2),(425,.45,1.7)])]
        sheet('far.png',states,w=325,h=197,cols=4)
    else: raise ValueError(group)

if __name__=='__main__':
    for group in sys.argv[1:]:label(group)
