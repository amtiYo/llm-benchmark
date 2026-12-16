"""Generate studio inspection recipes for authored art."""
import json
from model import *
from gear import NAMES,DIAL
from panels import SIZES,SCREEN,GAUGE
from resonance import PIVOTS
from trims import VENTS


def ue(loc=(0,0,0),rot=(0,0,0),s=(1,1,1)):
    p,y,r=rot
    a=np.eye(4)
    a[:3,:3]=Rotation.from_euler('xyz',[-r,-p,y],degrees=True).as_matrix()*s
    a[:3,3]=np.asarray(loc)/1000
    return a


def node(name,matrix):
    return {'name':'suit_'+name,'matrix':matrix.ravel().tolist()}


def loadout(k,root,charge=.83,reserve=120,aim=False):
    """Neutral pose for standalone model turntables, in millimetres."""
    name=NAMES[k]
    load=round(np.clip(charge,0.,1.)*SIZES[k])
    cell=load/SIZES[k]
    lcd=root @ ue(SCREEN,(-57.994617,0.,0.))
    out=[node(name,root),node(name+'_vent',root @ ue(VENTS[k],(0,0,48 if k==2 and aim else 0))),
         node('vortex_pod' if k==3 else name+'_core',root @ ue((23,-54,-6),(0,-90,0)))]

    def digits(plane,value,at,scale):
        if value<0:return
        seq=str(min(999,value))
        for i,c in enumerate(seq):
            point=np.array(at)+[0.,(i-.5*(len(seq)-1))*13.74*scale,0.]
            out.append(node('value_low' if value==0 else 'value'+c,plane @ ue(point,s=scale)))

    digits(lcd,load,(-4.73,-9.36,-1.02),1.)
    digits(lcd,reserve,(-4.73,14.31,-3.69),.42)
    if load:
        bar='cell_low' if cell<=.201 or load==1 else name+'_cell'
        out.append(node(bar,root @ ue(GAUGE,s=(1,cell,1))))
        if k!=2:
            out.append(node('indicator',root @ ue((-19.96,-16.8,75 if k==3 else 67))))
    else:
        out.append(node('cell_empty',root))
    if k==0:
        out.append(node('surge_runner',root @ ue(PIVOTS[k])))
    elif k==1:
        x,y,z=PIVOTS[k]
        for side,suffix in ((-1,'l'),(1,'r')):
            out.append(node('breaker_wing_'+suffix,root @ ue((x,side*y,z))))
    elif k==2:
        digits(root,load,(-86.12,47.41,95.34),.445)
        if not aim:
            for i in range(8):
                out.append(node('prism_iris',root @ ue((-61,0,110),(0,0,45*i))))
    else:
        out.extend((node('vortex_core',root @ ue((398,0,0))),node('vortex_tide',root @ ue(PIVOTS[k]))))
    return out


def write(name,frames,size=(1280,720),samples=4):
    (CACHE/(name+'.json')).write_text(json.dumps({'size':size,'samples':samples,'frames':frames}))


def basic(keys=(0,1,2,3)):
    frames=[]
    for k in keys:
        objects=loadout(k,ue((380,162,-139),(1,-5,-4)))
        frames.append({'id':'hip_'+NAMES[k],'objects':objects})
    for k in keys:
        objects=loadout(k,ue((390,0,-DIAL[k])),aim=True)
        frames.append({'id':'aim_'+NAMES[k],'objects':objects,'fov':42 if k==2 else 68})
    for k in keys:
        objects=loadout(k,ue())
        frames.append({'id':'oblique_'+NAMES[k],'objects':objects,
                   'eye':[-.275,-.67,.31],'look':[.125,0,-.013],'ortho':1.025})
    write('basic',frames)

if __name__=='__main__':
    import sys
    basic(list(map(int,sys.argv[1:])) or range(4))
