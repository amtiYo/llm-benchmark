"""Reproducible fetch of selected CC0 texture maps and sky illumination from Poly Haven."""
import hashlib, json, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

PROJECT=Path(__file__).resolve().parents[2]
CACHE=PROJECT/'Saved'/'Downloads'
CACHE.mkdir(exist_ok=True,parents=True)

def fetch(url, path, md5=None):
    if path.exists() and (not md5 or hashlib.md5(path.read_bytes()).hexdigest()==md5):return path
    tmp=path.with_suffix(path.suffix+'.tmp')
    subprocess.run(['curl','-sSfL','--retry','3','--max-time','90','-A','RiptideArt/1.0',url,'-o',str(tmp)],check=True)
    if md5 and hashlib.md5(tmp.read_bytes()).hexdigest()!=md5:raise ValueError('bad download '+url)
    tmp.replace(path)
    return path

def maps(key, layers=('Diffuse','nor_dx'), size='1k'):
    meta=json.loads(fetch('https://api.polyhaven.com/files/'+key,CACHE/(key+'.json')).read_text())
    out={}
    for layer in layers:
        ext='exr' if layer=='hdri' else 'jpg'
        m=meta[layer][size][ext]
        out[layer]=fetch(m['url'],CACHE/f'{key}_{layer}_{size}.{ext}',m['md5'])
    return out

SKIES=['kloofendal_38d_partly_cloudy_puresky','sunflowers_puresky','kloppenheim_05_puresky','kloofendal_48d_partly_cloudy_puresky','wasteland_clouds_puresky','qwantani_late_afternoon_puresky','evening_road_01_puresky','table_mountain_1_puresky','industrial_sunset_02_puresky','aristea_wreck_puresky','hilly_terrain_01_puresky','kloppenheim_03_puresky']
SURFACES=['metal_plate','rough_concrete','fine_grained_wood','denim_fabric','rusty_painted_metal','dark_rock_02','worn_asphalt']
TERRAIN=['leafy_grass','sand_03','rock_face_03','brown_mud_dry','sparse_grass','aerial_grass_rock','dirt','rocks_ground_05','bark_brown_02']
if __name__=='__main__':
    def get(x):
        try:maps(x,['hdri'] if x in SKIES else ('Diffuse','nor_dx'))
        except Exception as e: print('ERROR',x,e,flush=True)
        else:print('ready',x,flush=True)
    with ThreadPoolExecutor(4) as pool:list(pool.map(get, SKIES+SURFACES+TERRAIN))
