"""Measure sole-ground, elbow, knee, helmet and glove contact on the rig."""
from far import *
from math import *
from functools import lru_cache

@lru_cache(maxsize=108)
def cloud(name):return load(OUT/(name+'.bwm'))[0]['pos'].astype(np.float64)

def key(n):
    for suffix in ('Scout','Signal','Mare','Ridge'):n=n.replace(suffix,'')
    for hand in ('ManGrip','ManRest','ManToss','ManFlick'):n=n.replace(hand,'ManGlove')
    return n

def geometry(args):
    info={}
    for n,p,R in pose(args):
        if not (OUT/(n+'.bwm')).is_file() or n=='ManChute':continue
        info[key(n)]=(p,R,n)
    return info
def metrics(args):
    info=geometry(args)
    def pos(k):return info['Man'+k][0]
    def points(k):
        p,R,n=info['Man'+k]
        return cloud(n)@R.T+p
    root=pos('Pelvis')
    h=points('Head')
    foot=pos('BootL')
    knee=pos('CalfL')
    b=points('BootL')
    ss=[root[2],foot[0],foot[1],foot[2],b[:,2].min(),knee[0],knee[1],knee[2],h[:,2].max()]
    if 'ArmCarbineLow' in info:
        gun,R,_=info['ArmCarbineLow']
        for hand,wrist in [('GloveL',[23.2,-5.89,-5.74]),('GloveR',[-6.73,3.54,-10.65])]:
            ss.append(np.linalg.norm(pos(hand)-(gun+R@v(wrist))))
    return np.array(ss)
def walk():
    for speed in [168,576]:
        print('speed',speed,'  hips.z  foot.xyz  floor   knee.xyz    crown   hand errors')
        for p in np.linspace(0,1,16,endpoint=False):
            m=metrics([0,0,p*2*pi,0,speed,0,0])
            print('%4.2f'%p,*['%5.1f'%n for n in m])
def modes():
    for name,args in dict(fly=[3],dive=[3,0,0,1,2400],canopy=[4],swim=[6],back=[5,0,0,0,0,0,0,0,0,0,0,1],
                        front=[5,0,0,1,0,0,0,0,0,0,0,1],crouch=[0,0,0,0,0,0,1,0,1]).items():
        print(name)
        for k,(p,R,n) in geometry(args).items():
            pts=cloud(n)@R.T+p
            print(' %-16s'%n,'z %5.1f ... %5.1f'%(pts[:,2].min(),pts[:,2].max()))
def contact():
    for mode in [5,8,1]:
        print('mode',mode,'minimum z by part')
        print('        pelvis   vest    head   armL sleeve gloveL   armR sleeve gloveR thighL calfL  bootL thighR  calfR  bootR')
        for i in range(12):
            values=[]
            for key,(p,R,n) in geometry([mode,0,0,i,0,0,0,0,0,0,0,1]).items():
                if key.startswith('Man'):values.append((cloud(n)@R.T+p)[:,2].min())
            print('  %2d    '%i,*['%5.1f'%x for x in values])
if __name__=='__main__':walk();modes();contact()
