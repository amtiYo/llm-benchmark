"""Lighted locator float over submerged aid canisters. Units in metres."""
import math
from grove import Model, p, color, up, d, side, norm

NAVY=0x203649
CORD=0x152634
TURQUOISE=0x168f96
CREAM=0xf2e5c4
LENS=0x8bfaf6
BRASS=0xb47c36
STEEL=0x87a5a9
for lod,n in enumerate((48,23,10)):
    o=Model()
    def paint(pos,normal,shade,uv=(0.,0.),glow=0.):
        return o.add(pos,normal,uv,color(shade),2 if not glow else 0,glow,
                     .41 if shade!=CORD else .64,.76 if shade in [BRASS,STEEL] else .14)
    def course(center,lo,hi,r0,r1,shade,glow=0.,steps=n):
        for j in range(steps+1):
            v=j/steps
            axis=d(v*math.tau)
            normal=norm(axis*(hi-lo)+up*(r0-r1))
            for z,r,h in [(lo,r0,0.),(hi,r1,1.)]:
                k=paint(center+axis*r+z*up,normal,shade,(v*2,h*(hi-lo)*2),glow)
            if j and r0>0.:o.tri(k-3,k-1,k)
            if j and r1>0.:o.tri(k-3,k,k-2)
    if lod==0:
        body=[(-.29,.17,NAVY),(-.21,.327,NAVY),(.05,.35,TURQUOISE),(.081,.35,CREAM),
              (.093,.369,NAVY),(.154,.369,CORD),(.171,.339,NAVY),(.22,.31,TURQUOISE),
              (.26,.27,CREAM),(.29,.226,TURQUOISE),(.29,.11,NAVY),(.36,.09,STEEL),
              (.377,.066,NAVY),(.61,.057,CREAM),(.626,.113,BRASS),(.668,.108,NAVY),
              (.681,.095,LENS),(.797,.095,LENS),(.817,.11,NAVY),(.839,.101,TURQUOISE),
              (.853,.037,CREAM),(.856,.0,STEEL)]
    else:
        body=[(-.29,.158,NAVY),(.062,.35,TURQUOISE),(.148,.359,CORD),(.224,.304,TURQUOISE),
            (.26,.27,CREAM),(.29,.21,TURQUOISE),(.29,.062,NAVY),(.639,.066,CREAM),
            (.665,.112,NAVY),(.802,.112,LENS),(.849,.0,NAVY)]
    prev=(-.29,0.)
    for z,b,t in body:
        course(p(),prev[0],z,prev[1],b,t,4.1 if t==LENS else 0.)
        prev=(z,b)
    if lod<2:
        for i in range(6):
            axis=d(math.pi*i/3.)
            pts=[axis*.22+up*.29,axis*.17+up*.38,axis*.1+up*.52,axis*.1+up*.627]
            o.tube(pts,[.013,.013,.012,.01],7 if not lod else 4,color(STEEL),2)
            if lod==0:
                course(axis*.099,.674,.806,.005,.005,NAVY,0.,5)
                if i==0:
                    for k in range(4):course(p(),.679+.032*k,.684+.032*k,.097,.097,STEEL,0.,23)
        spine=[d(k*math.tau/32.)*.239+up*.288 for k in range(33)]
        o.tube(spine,[.014]*33,5,color(STEEL),2)
    if lod==0:
        for i in range(18):
            axis=d(math.tau*i/18.)
            course(.275*axis,.238,.253,.011,.011,BRASS,0.,6)
            course(.275*axis,.253,.255,.011,.0,STEEL,0.,6)
    o.save('float_sonar',lod)
