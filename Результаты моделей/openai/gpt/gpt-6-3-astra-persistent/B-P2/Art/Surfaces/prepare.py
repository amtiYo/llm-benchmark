"""Pack tiling surfaces and a consistently exposed reflection set for the Mac."""
from library import *
from scipy.ndimage import gaussian_filter
out=root/'Art/Surfaces/Ready'
out.mkdir(exist_ok=True)
def save(name,x):
    Image.fromarray(np.uint8(np.clip(x,0,255))).save(out/(name+'.png'), compress_level=2)
def rgb(p,n,mode='RGB'):
    return np.asarray(Image.open(p).convert(mode).resize((n,n),Image.Resampling.LANCZOS),np.float32)
def load(name, res):
    n=1024 if res=='1k' else 2048
    try: c=rgb(asset(name,'Diffuse',res),n)
    except: c=rgb(asset(name,'diff',res),n)
    try: norm=rgb(asset(name,'nor_dx',res),n)
    except:
        norm=rgb(asset(name,'nor_gl',res),n)
        norm[:,:,1]=255-norm[:,:,1]
    try:
        arm=rgb(asset(name,'arm',res),n)
        c*=(.33+.67*arm[:,:,:1]/255)
        norm[:,:,2]=arm[:,:,1]
    except: norm[:,:,2]=196
    return c,norm
def prepare(d):
    k,name,res=d
    if (out/(k+'.png')).exists() and (out/(k+'_P.png')).exists(): return
    c,n=load(name,res)
    print(k,'mean',np.mean(c,axis=(0,1)),flush=True)
    save(k+'_P',n)
    save(k,c)
def gen_sky(name):
    k='Sky'+str(skies.index(name))
    x=hdr(name,'4k')[:1024]
    x=np.nan_to_num(x,copy=False)
    m=np.median(x)
    x=x/np.maximum(m,.00001)*.78
    # Encode linear HDR in RGB + shared multiplier. Highlights above 11 roll toward white, sun disc is projected in HLSL
    d=np.max(x,axis=2)
    a=np.where(d>3,(3+np.log1p(np.maximum(d-3,0))*.78)/np.maximum(d,.001),1)
    x*=a[:,:,None]
    x=np.minimum(x,12)
    idx=np.nanargmax(d)
    row,col=divmod(idx,d.shape[1])
    print(k,'peak UV',col/4096,row/1024,'elevation',90*(1-row/1024),'mean',np.mean(x,axis=(0,1)),flush=True)
    save(k,255*np.power(x/12,1/2.2))
    save(k+'Small',255*np.power(x.reshape(128,8,512,8,3).mean(axis=(1,3))/12,1/2.2))
def noise():
    rng=np.random.default_rng(42)
    n=1024
    def layer(rad):
        a=rng.standard_normal(size=(n,n)).astype('f')
        if rad: a=gaussian_filter(a,rad,mode='wrap')
        return a/np.std(a)
    cloud=sum(layer(s)*a for s,a in [(1,.1),(2,.15),(5,.27),(12,.37),(30,.6),(70,.77)])
    cloud2=sum(layer(s)*a for s,a in [(0,.2),(1,.31),(3,.43),(9,.5),(21,.53),(60,.5)])
    grain=layer(.4)*.68+layer(1.7)*.53+layer(12)*.27
    scuff=np.array(Image.fromarray(layer(.52)).resize((n,n//10),Image.Resampling.BICUBIC).resize((n,n),Image.Resampling.BICUBIC))*3
    save('Noise_P',127.5+np.stack([cloud*45,cloud2*49,grain*48,scuff*40],2))
    save('TWhite',np.full((16,16,3),255))
tex=[('Karst','marble_cliff_04','2k'),('Lime','rock_face_03','2k'),
('Meadow','grass_ground','2k'),('Marsh','grass_path_2','2k'),('Earth','dry_ground_rocks','2k'),('Bluff','aerial_rocks_01','2k'),
('Coast','coast_sand_01','2k'),('Dunes','aerial_beach_01','1k'),('Chalk','gray_rocks','1k'),
('Paving','worn_asphalt','2k'),('Trunk','pine_bark','1k'),('Graze','withered_grass','1k'),
('Stone','rustic_stone_wall_02','1k'),('Brick','old_stone_wall_02','1k'),('Wall','worn_plaster_wall','1k'),('Render','white_stucco_02','1k'),
('Patina','worn_corrugated_iron','1k'),('Slab','concrete_wall_007','1k'),('Panel','concrete_slab_wall','1k'),('Cement','concrete_layers_02','1k'),
('Floor','concrete_floor_worn_02','1k'),('Stains','dirty_concrete','1k'),('Tile','clay_roof_tiles_03','1k'),('Planks','worn_planks','1k')]
skies=['kloofendal_38d_partly_cloudy_puresky','kloppenheim_06_puresky','table_mountain_2_puresky','kloofendal_28d_misty_puresky','overcast_soil_puresky']
if __name__=='__main__':
    noise()
    for name in skies: gen_sky(name)
    with concurrent.futures.ThreadPoolExecutor(2) as q:
        list(q.map(prepare,tex))

def skylight_cubes():
    for idx,name in enumerate(skies):
        x=hdr(name)[:256]
        x=np.clip(x/np.median(x)*.84,0,4)
        data=np.ones((512,1024,4),dtype='<f2')
        data[:256,:,:3]=x[:,:,:3]
        f=(np.arange(256)/256)**.7
        data[256:,:,:3]=np.array([.19,.176,.153])[None,None,:]+(.98*(1-f)[:,None,None]**9)*[.12,.18,.26]
        data.tofile(out/('Light%d.cube'%idx))
if __name__=='__main__': skylight_cubes()
