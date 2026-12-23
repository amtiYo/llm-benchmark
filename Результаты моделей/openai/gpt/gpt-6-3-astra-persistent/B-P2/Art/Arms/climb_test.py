"""Silent first-person preview and mathematical checks for ArmClimb.inl."""
from pose import *
from climb import ELBOW_R,side
from functools import lru_cache

SITES={
    'Pier':(57.,30.5,364.,44.,81.),
    'Ship':(67.04,30.,531.,34.,83.),
    'Ferry':(60.,30.,836.,34.,87.),
    'Tower':(50.,30.,960.,48.,93.),
    'Chapel':(59.,848./28.,848.,42.,114.),
    'Beacon':(62.,2140./70.,2140.,39.6,114.)
}
anim.climb_model.restype=ctypes.c_char_p
anim.climb_hand.restype=ctypes.c_char_p
names=[anim.climb_model(j).decode('utf-8') for j in range(5)]

def climb(site='Pier',deck=220.,time=0.,speed=168.,mount=1.,dismount=0.):
    x,r,h,half,rise=SITES[site]
    state=np.array([time,h-deck,x,r,h,mount,dismount,speed,site=='Ferry'],dtype=np.float32)
    out=np.empty(60,dtype=np.float64)
    anim.sample_climb(ptr(state.ctypes.data),ptr(out.ctypes.data))
    return out.reshape(5,4,3)

@lru_cache(maxsize=7)
def rig(key):return read(key)

def arms(**kwargs):
    matrices=climb(**kwargs)
    site=kwargs.get('site','Pier');deck=kwargs.get('deck',220.)
    x,r,h,half,rise=SITES[site]
    state=np.array([0,h-deck,x,r,h,1.,0.,0.,site=='Ferry'],dtype=np.float32)
    transformed=[]
    for j,key in enumerate(names):
        if j<2:key=anim.climb_hand(int(j==0),ptr(state.ctypes.data)).decode('utf-8')
        vertices,i=rig(key)
        v=vertices.copy();p=matrices[j,0];m=matrices[j,1:]
        v['p']=v['p']@m+p;v['n']=v['n']@m;transformed.append((v,i))
    return merge(transformed)

def ladder(site,deck):
    x,r,h,w,z=SITES[site]
    g=Mesh('frame')
    m=M((226,161,53),.53,.39,'paint',.83,.369)
    for s in (-1.,1.):
        if site in ('Chapel','Beacon'):
            box(g,(x,w*s,deck-189),(9.83,6.74,378),STEEL,b=.32)
            box(g,(x,w*s,deck+53),(10.2,7.2,106),m,b=.24)
        else:
            zr=3.7 if site=='Ship' else 4.7 if site=='Pier' else 4.4
            cyl(g,'z',(x,w*s,deck+z-236),zr,469,m,n=11)
        for k in range(5):
            box(g,(x+16,w*s,deck-k*142),(33,7,9),IRON,b=.21)
    for k in range(24):
        a=deck-k*r-(2. if site=='Tower' else 0.)
        if a< -92 or a>330:continue
        metal=m if k<=2 or k%4==0 else IRON
        if site in ('Chapel','Beacon'):cyl(g,'y',(x,0,a),2.39,2*w,metal,n=11)
        else:
            width=7.8 if site=='Tower' else 7.5 if site=='Pier' else 8.
            height=6.1 if site=='Tower' else 4.7 if site=='Pier' else 5.
            box(g,(x,0,a),(width,2*w,height),metal,b=.15)
            box(g,(x-.7,0,a+height*.5),(.86*width,2*w-12,1.31),STEEL,b=.071)
            if site=='Tower':box(g,(x-5.6,0,a),(2.,89.,6.),m,b=.12)
    box(g,(x+44,0,deck-178),(8.,400.,366.),GRAY)
    return g.data()

def shot(site='Pier',deck=210.,pitch=0.,yaw=0.,bob=0.,size=(576,324),aa=1,**kw):
    d=merge([arms(site=site,deck=deck,**kw),ladder(site,deck)])
    return render(d,'climbview',at=(0,bob,163.),rot=(pitch,yaw,0),size=size,aa=aa,fov=90.)

def contact_sheet(rows,name,cols=3,width=483,aa=1):
    w=width;h=round(w*9./16.)
    page=Image.new('RGB',(cols*w,h*math.ceil(len(rows)/cols)))
    draw=ImageDraw.Draw(page)
    for j,item in enumerate(rows):
        frame=shot(size=(w,h),aa=aa,**item)
        x,y=(j%cols)*w,(j//cols)*h
        page.paste(frame,(x,y))
        label=' '.join(k[:2]+' '+str(round(v,2) if isinstance(v,float) else v) for k,v in item.items())
        draw.text((x+7,y+6),label,font=font(15),stroke_width=1,stroke_fill='black',fill='white')
    page.save(CACHE/(name+'.jpg'),quality=94)

def check_climb(verbose=False):
    for name in names+['ArmClimbRailL','ArmClimbRailR']:assert (CONTENT/(name+'.bwm')).exists()
    for site,(x,r,h,w,z) in SITES.items():
        prev=None
        step=0.
        clearance=999.
        held=0;total=0
        shoulder=[]
        for d in np.arange(0.,min(h,430.),.25):
            t=climb(site,d,speed=192.)
            assert np.isfinite(t).all()
            assert np.max(np.abs(np.linalg.det(t[:,1:])-1.))<1.e-6
            if prev is not None:
                step=max(step,float(np.max(np.linalg.norm(t[:,0]-prev[:,0],axis=1))))
            prev=t
            for j in range(2):
                k=t[j]
                assert np.linalg.norm(np.array(side(ELBOW_R,j==0))@k[1:]+k[0]-t[j+2,0])<1.e-6
                deck=d-(2. if site=='Tower' else 0.)
                if d>=242.:
                    if abs(k[0,0]-x+(1.53 if site=='Tower' else 0.))<.0005:
                        v=(k[0,2]-deck)/r
                        assert abs(v-round(v))<.00025,(site,d,j,k,v)
                        held+=1
                    total+=1
                end=t[j+2,0]-t[j+2,1]*31.8
                shoulder.append(end)
                segment=np.linspace(t[j+2,0],end,10)
                clearance=min(clearance,float(np.min(np.linalg.norm(segment-np.array([0,0,163]),axis=1))))
        if verbose:
            print(site,'held',round(held/total,3),'step',round(step,3),'camera clearance',round(clearance,2),'shoulders',np.min(shoulder,axis=0).round(2),np.max(shoulder,axis=0).round(2),flush=True)
        assert .475<held/total<.603
        assert step<1.6,(site,step)
        assert clearance>15.,(site,clearance)
        for m in np.linspace(0.,1.,49):
            for d in (0.,h):
                t=climb(site,d,mount=m)
                assert np.isfinite(t).all()
            assert np.isfinite(climb(site,0.,dismount=m)).all()

if __name__=='__main__':
    import sys
    p=sys.argv[1:]
    if 'normal' in p:
        contact_sheet([dict(site='Beacon',deck=d,pitch=a) for a in (24.,0.,-16.) for d in [350.,340.,330.,320.,310.,300.]],'climb',cols=3)
    if 'views' in p:
        contact_sheet([dict(site='Tower',deck=320.,pitch=a,yaw=y) for a in (66.,24.,0.,-26.,-49.,-68.) for y in (0.,34.,71.)],'climbangles')
    if 'top' in p:
        contact_sheet([dict(site='Pier',deck=d,pitch=p0) for d,p0 in [(230.,3.),(190.,3.),(174.,5.),(160.,5.),(147.,8.),(124.,9.),(106.,10.),(91.,-4.),(77.,-15.),(61.,-26.),(47.,-31.),(22.,-43.)]],'climbtop')
    if 'grips' in p:
        contact_sheet([dict(site=a,deck=d,pitch=b,yaw=y) for a in ('Chapel','Ship','Tower','Pier') for d,b,y in ((148.,16.,-31.),(117.,9.,36.),(71.,-31.,27.))],'grips',cols=3,width=471)
    if 'hero' in p:
        shot(site='Beacon',deck=335.,pitch=7.,size=(1104,621),aa=2).save(CACHE/'climbhero.png')
    if 'check' in p:check_climb(True)
