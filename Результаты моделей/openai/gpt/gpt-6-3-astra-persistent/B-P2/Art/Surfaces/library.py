"""One-time material source collection. Only CC0 surfaces & skies. No meshes."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import requests,json,concurrent.futures,hashlib,time,sys
root=Path(__file__).resolve().parents[2]
cache=root/'.local/maps'
cache.mkdir(exist_ok=True,parents=True)
def fetch(url,filename,verify=None):
    dst=cache/filename
    if dst.exists() and (verify is None or hashlib.md5(dst.read_bytes()).hexdigest()==verify):
        return dst
    for attempt in range(3):
        try:
            resp=requests.get(url,headers={'User-Agent':'Breakwater/1.0'},timeout=40)
            resp.raise_for_status()
            if verify: assert hashlib.md5(resp.content).hexdigest()==verify
            dst.write_bytes(resp.content)
            return dst
        except Exception as e:
            print(e,filename, flush=True); time.sleep(.5)
    raise RuntimeError(url)
def asset(name,kind='Diffuse',res='1k',ext='jpg'):
    item=fetch('https://api.polyhaven.com/files/'+name,name+'.json')
    meta=json.loads(item.read_bytes())
    d=meta[kind][res][ext]
    return fetch(d['url'],d['url'].split('/')[-1],d.get('md5'))
def hdr(name,res='1k'):
    import OpenEXR
    f=OpenEXR.File(str(asset(name,'hdri',res,'exr')))
    return next(iter(f.channels().values())).pixels[:,:,:3].astype('f')
def sample(name):
    if name.endswith('_puresky'):
        x=hdr(name)
        x=x[:int(x.shape[0]*.54)]
        x=x/max(np.median(x),1e-5)*.8
        x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14)
        return Image.fromarray((np.clip(x,0,1)**(1/2.2)*255).astype('uint8')).resize((440,116),Image.Resampling.LANCZOS)
    return Image.open(asset(name)).convert('RGB').resize((160,160),Image.Resampling.LANCZOS)
def sheet(names,columns,dest):
    with concurrent.futures.ThreadPoolExecutor(4) as q:
        ims=list(q.map(sample,names))
    sw,sh=ims[0].size
    sh+=20
    fin=Image.new('RGB',(columns*sw,((len(ims)+columns-1)//columns)*sh))
    draw=ImageDraw.Draw(fin)
    for i,im in enumerate(ims):
        x=(i%columns)*sw;y=i//columns*sh
        fin.paste(im,(x,y));draw.text((x+1,y+sh-18),names[i],fill='white')
    fin.save(root/'QA'/dest,quality=94)
if __name__=='__main__':
    sheet([s+'_puresky' for s in 'kloofendal_38d_partly_cloudy qwantani_late_afternoon aristea_wreck lonely_road_afternoon kloofendal_28d_misty kloppenheim_06 drackenstein_quarry farmhouse_sunset industrial_sunset_02 qwantani_mid_morning wasteland_clouds qwantani_afternoon table_mountain_2 qwantani_sunset mud_road'.replace('farmhouse_sunset','belfast_sunset').split()],3,'skies.jpg')
    sheet('aerial_grass_rock withered_grass sparse_grass grass_path_2 grass_path_3 leafy_grass grass_ground rocky_terrain rocky_terrain_02 rocky_terrain_03 dry_ground_rocks aerial_rocks_01 coast_land_rocks_01 gray_rocks coast_sand_01 coast_sand_02 sand_01 aerial_beach_01 dry_river_pebbles stony_dirt_path gravel_road sandy_gravel_02 gravelly_sand dirt_aerial_03 worn_asphalt asphalt_03 asphalt_05 pine_bark old_stone_wall_02 rustic_stone_wall_02 worn_plaster_wall rough_plaster_03 white_stucco_02 plastered_wall_05 white_plaster_rough_02 worn_corrugated_iron concrete_wall_006 concrete_wall_007 concrete_slab_wall concrete_layers_02 concrete_floor_worn_02 dirty_concrete concrete_block_wall_02 clay_roof_tiles_02 clay_roof_tiles_03 roof_tiles_14 worn_planks wood_planks_dirt'.split(),8,'surfaces.jpg')
