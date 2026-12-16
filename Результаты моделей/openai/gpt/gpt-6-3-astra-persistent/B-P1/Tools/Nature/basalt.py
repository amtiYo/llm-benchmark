"""Fracture sets for the coastal and highland basalt. All dimensions in meters.
Each eroded face shares a common bedding plane with the rocks beside it.
The four mesh budgets keep the same primary fracture directions and silhouette."""
from grove import Model, p, color, norm, up, cross, d
from math import sin,cos,pi,tau
import numpy as np
from random import Random

def field(a):
    return .46*sin(a*7.1)+.30*sin(a*3.1)+.16*sin(a*12.7)+.08*cos(a*21.31)

def shard(o,lod,seed,origin,scale,rot,tilt,stone,minor=False):
    rnd=Random(seed);r=rnd.uniform
    polar=np.array([r(.82,1.15) for _ in range(13)])
    phase=r(0,tau)
    shear=p(r(-.18,.16),r(-.17,.23),0)
    exponent=r(.59,.89)
    cutA=norm(p(r(-.46,.46),r(-.49,.49),1))
    cutB=norm(p(r(-.59,.47),r(-.31,.42),1))
    deviation=field(seed*1.1)*.083
    layers=(
        [(-1.36,.71),(-.32,1.),(.06,.983),(.27,.96),(.32,.838),(.39,.931),(.56,.895),(.84,.80),(.93,.75),(1.,.55)],
        [(-1.23,.73),(-.30,1.),(.28,.92),(.49,.88),(.85,.78),(1.,.56)],
        [(-1.24,.81),(.17,.976),(.92,.66)],
        [(-1.15,.88),(.29,.91),(.86,.61)]
    )[min(3,lod+int(minor and lod<2))]
    side_count=[15,9,6,5][min(3,lod+int(minor))]
    vectors=[]
    for j in range(side_count):
        a=tau*j/side_count+phase
        angular=np.array([cos(a),sin(a),0])
        frac=(a/tau*13)%13
        taper=np.interp(frac,np.arange(14),np.append(polar,polar[0]))
        v=np.sign(angular)*abs(angular)**exponent
        vectors.append(v*taper)
    faces=[]
    M=np.array([d(rot),d(rot+pi*.5),up])
    for n,(h,wide) in enumerate(layers):
        ring=[]
        for j,v in enumerate(vectors):
            a=tau*j/side_count+phase
            ledge=h<=.47
            wx=wide*(1.+.098*field(.83*a+h*.26+seed)+.035*sin(a*5.+h*31.))
            q=v*wx+shear*h
            cap=min(.995-np.dot(q,cutA),1.08-np.dot(q,cutB))+.067*field(a+seed)
            if ledge:z=h+.047*sin(2*a+phase)+.031*field(h*2.7+a*.37)
            else:z=.43+(h-.43)*max(.23,(cap-.43)/.57)
            q[2]=z+tilt[0]*q[0]+tilt[1]*q[1]+deviation
            world=origin+M.T@(q*scale)
            val=(.81+.12*min(1.2,z)+.085*field(phase+a*.4+1.91*z))
            if .28<h<.37:val*=.51
            ring.append((world,val))
        if n>0:
            for j in range(side_count):
                i=(j+1)%side_count
                faces.append((prev[j],prev[i],ring[j]))
                faces.append((ring[j],prev[i],ring[i]))
        prev=ring
    center=np.mean([v[0] for v in prev],0)+p(0,0,.063*scale[2])
    for j in range(side_count):faces.append((prev[j],prev[(j+1)%side_count],(center,.98)))
    normal_list=[]
    adjacent={}
    for face in faces:
        x,y,z=[q[0] for q in face]
        n=norm(cross(y-x,z-x));normal_list.append(n)
        for q,col in face:adjacent.setdefault(tuple(q),[]).append(n)
    for face,n in zip(faces,normal_list):
        if np.linalg.norm(n)<.9:continue
        start=len(o.v)
        t=norm(cross(n,p(0,1,0) if abs(n[1])<.87 else up))
        b=cross(n,t)
        slope=.94+.085*n[2]+.051*field(n[0]+phase)
        for q,v in face:
            smooth=norm(np.sum([a for a in adjacent[tuple(q)] if a@n>.49],0))
            N=norm(n*.27+smooth*.73)
            o.add(q,N,(q@t,q@b),stone*v*slope,6,0.,.86)
        o.tri(start,start+1,start+2)

def build(kind,lod):
    seed=2743+kind*7919; rnd=Random(seed);r=rnd.uniform
    o=Model()
    stone=color([0xe5ddd1,0xb6b8bf,0xc0b29f,0xcccfce,0xbdbea8,0xb8a99d][kind])
    tilt=p(r(-.114,.114),r(-.243,.131),0.)
    # Offset blocks leave narrow, dark joints and fretted edges. Several
    # profiles are almost horizontal reefs, others are broken upright spurs.
    pieces=[
    [(-.29,.06,.71,.89,1.,.22),(.55,.00,.54,.79,.78,-.18),(.22,.71,.48,.30,.48,-.32),(-.64,-.60,.39,.45,.58,.14)],
    [(-.43,.04,.57,.71,.82,.22),(.16,.27,.39,.61,1.,-.08),(.67,.02,.44,.68,.67,.04),(.11,-.44,.68,.42,.49,-.13)],
    [(.13,-.09,.97,.77,.80,.02),(-.47,.53,.60,.44,.59,-.34),(.68,.30,.38,.38,.56,.14),(-.74,-.49,.33,.32,.54,-.48)],
    [(-.03,.12,.87,.7,1.,-.24),(-.69,.13,.43,.78,.53,.16),(.38,-.53,.61,.41,.42,-.07),(.71,.34,.34,.51,.63,.1)],
    [(-.36,-.09,.69,.76,.61,-.08),(.43,.05,.62,.81,.95,.1),(-.15,.54,.49,.43,.45,.15),(.39,-.56,.36,.33,.57,-.19)],
    [(-.11,.02,.93,.91,.94,.18),(.31,-.67,.66,.29,.45,.37),(.29,.74,.58,.28,.61,-.30),(.85,.22,.33,.65,.56,-.11)]][kind]
    num=[4,4,3,2][lod]
    for j,(x,y,a,b,h,rot) in enumerate(pieces[:num]):
        shard(o,lod,seed+j*201,p(x,y,-.055),p(a,b,h),rot,tilt,stone*r(.94,1.04),j>1)
    if lod<2:
        for i in range(9 if lod==0 else 4):
            q=d(tau*i/9)*.91+p(0,0,r(-.23,-.025))
            s=r(.15,.43)
            shard(o,min(lod+1,3),seed+811+i,q,p(s,s*.95,s*.85),r(-.5,.5),tilt,stone*.91,True)
    o.save(f'wild_crag{kind}',lod)

if __name__=='__main__':
    for i in range(6):
        for level in range(4):build(i,level)
