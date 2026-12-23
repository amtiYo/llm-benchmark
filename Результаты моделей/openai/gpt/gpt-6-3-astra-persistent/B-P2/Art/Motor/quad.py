"""Production assembly for the Tramontana Q7 scout quad. All dimensions in cm."""
from quad_core import *
from quad_frame import frame_all
from quad_fairing import skin_all
from quad_controls import cluster
from quad_load import load_all
from wreck_core import between,ramp,clip,blend

def damage(m):
    # A glancing impact folds a small section of each opposite corner and
    # scorches the loaded right-hand side. Preserve suspension clearance.
    a=np.frombuffer(b''.join(m.v),dtype=DTYPE).copy()
    p=a['p'].astype('d')
    x,y,z=p.T
    nose=between(p,(93.,39.,82.),(47.,31.,24.))
    tail=between(p,(-92.,-40.,91.),(36.,44.,28.))
    engine=between(p,(2.,-17.,67.),(71.,36.,43.))
    flare=clip(1.11*nose+.64*tail+.61*engine)
    wave=.36*np.cos(x*.17+y*.13+z*.09)+.31*np.sin(x*.31-y*.21+.21*z)+.27*np.cos(y*.11+z*.29)
    dark=clip(.86*flare*(1.+wave*.47))
    glow=a['m'][:,2]>.01
    dark[glow]=.0
    albedo=a['c'][:,:3].astype('d')
    burnt=blend(albedo*.47,(44.,37.,31.),.69+.21*wave)
    a['c'][:,:3]=np.clip(blend(albedo,burnt,dark),4.,255.).astype('u1')
    a['m'][:,0]=np.maximum(a['m'][:,0],dark*.77)
    def crush(p):
        x,y,z=p.T
        n=between(p,(101.,39.,83.),(23.,33.,27.))
        t=between(p,(-104.,-37.,81.),(21.,24.,16.))
        return p+np.column_stack((-3.9*n+2.7*t,1.9*n+1.1*t,
                              2.3*n*np.sin(y*.31+x*.27)-1.2*t*np.sin(x*.31-y*.47)))
    move(a,crush)
    m.v=[v.tobytes()for v in a]

def assembly(f,hit):
    m=start('Hit' if hit else '' if f else 'Low',317)
    frame_all(f)
    skin_all(f,hit)
    load_all(f,hit)
    if hit:damage(m)
    cluster(f)
    finish(m,39 if f else 16,21.,.51 if f else .47)

def build():
    for f,hit in ((True,False),(False,False),(True,True)):assembly(f,hit)
if __name__=='__main__':build()

