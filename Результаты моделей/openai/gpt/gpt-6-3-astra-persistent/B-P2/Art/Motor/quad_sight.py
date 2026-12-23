from quad_core import *
from io import StringIO
def tester(infile):
    exe=WORK/'quadcast'
    if any(not exe.exists()or exe.stat().st_mtime<pth.stat().st_mtime for pth in (HERE/'quad_cast.cpp',HERE/'inspect.cpp')):
        subprocess.run(['clang++','-std=c++17','-O3',str(HERE/'quad_cast.cpp'),'-o',str(exe)],check=True)
    stream=subprocess.Popen([exe,infile],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def hits(a,b,mode='edge'):
        a,b=np.broadcast_arrays(np.atleast_2d(a),np.atleast_2d(b))
        text=StringIO()
        text.write('%s %d\n'%(mode,len(a)))
        np.savetxt(text,np.column_stack((a,b)),fmt='%.5f')
        stream.stdin.write(text.getvalue());stream.stdin.flush()
        blocked=np.fromstring(stream.stdout.readline(),dtype='i4',sep=' ')
        assert blocked[0]==len(blocked)-1
        mask=np.zeros(len(a),dtype=bool)
        mask[blocked[1:]]=True
        return mask
    return hits,stream
def wheel_outer():
    a,i=load('MotQuadTire')
    p=a['p'].astype('d')
    return np.unique(p[np.hypot(p[:,0],p[:,2])>25.],axis=0)
def contact(stream,item):
    name,p,r,k,_=item
    stream.stdin.write('contact "'+str(path_for(name))+'" '+' '.join(str(x)for v in [p,*r,k]for x in v)+'\n')
    stream.stdin.flush()
    row=np.fromstring(stream.stdout.readline(),dtype='d',sep=' ')
    assert len(row)==1+row[0]*3
    return row[1:].reshape(-1,3)
def run():
    # One cycle spans two staggered lugs. Check the upright edges as well
    # as the wider innermost and outermost Ackermann sweeps.
    tire=wheel_outer()[::6]
    wheels=blocked=steering=outside=visible=0
    hits=[]
    for damaged in (False,True):
        ray,proc=tester(path_for('MotQuadHit'if damaged else'MotQuad'))
        for steer in np.linspace(-1.,1.,9):
            for d in (-11.,-5.,.0,6.,12.):
                for travel in (.0,3.2,6.41):
                    lift=1. if d<-.1 else .0
                    cam,_,items,_=pose(steer=steer,travel=travel,wheels=(d,)*4,speed=2100.,stand=lift,damage=damaged)
                    if d==.0 and travel==.0:
                        h=contact(proc,items[1])
                        # The stem is supported at its center by a fork, wiring
                        # and rubber grommet. All outward travel must be clear.
                        x,y,z=h.T
                        miss=(x<36.)|(x>48.)|(abs(y)>6.7)|(z<101.)|(z>117.3)
                        steering+=1
                        if miss.any():hits.append(('bar',damaged,steer,h[miss][:6]))
                    for k,part in enumerate(items[2:6]):
                        if k>1 and abs(steer)<.99:continue
                        h=contact(proc,part)
                        wheels+=1
                        if len(h):
                            blocked+=1
                            hits.append(('tire',damaged,k,steer,d,travel,h[:5]))
                        # The fixed inner fenders block the tire from the
                        # first-person camera. Sample crown and sidewall rays.
                        if trace_visibility(steer,d,travel):
                            _,loc,basis,scale,atlas=part
                            p=tire@np.asarray(basis)+np.asarray(loc)
                            show=~ray(cam,p,'sight')
                            outside+=len(show)
                            visible+=show.sum()
                            if show.any():hits.append(('visible',damaged,k,steer,d,p[show][:5]))
        proc.stdin.close();proc.wait()
    print(f'{wheels} tire sweeps, {blocked} touching. {steering} steering sweeps. {outside} camera rays, {visible} visible tire points.')
    for hit in hits[:10]:print(hit)
    assert not hits
def trace_visibility(steer,d,travel):
    return travel==.0 and (abs(steer)>.99 or abs(steer)<.1 or d in (-11.,.0,12.))
if __name__=='__main__':run()
