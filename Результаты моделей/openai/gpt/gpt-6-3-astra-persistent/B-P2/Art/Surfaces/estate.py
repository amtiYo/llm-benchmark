"""Reproject repeating materials onto a single 4k atlas for the district meshes."""
from prepare import *
add=[('Board','old_wood_floor','1k'),('Pavers','concrete_pavers_02','1k'),('Ceramic','interior_tiles','1k'),('Sheet','box_profile_metal_sheet','1k'),('Shutter','worn_shutter','1k')]
materials=[
    ('Render',171,.22),('Wall',158,.39),('Brick',144,.74),('Stone',138,.76),
    ('Slab',153,.39),('Floor',131,.51),('Stains',136,.31),('Tile',123,.92),
    ('Board',137,.43),('Patina',137,.7),('Cement',134,.53),('Panel',166,.29),
    ('Pavers',129,.5),('Ceramic',153,.53),('Sheet',151,.03),('Shutter',138,.34)
]
def assemble(packed):
    m=Image.new('RGB',(4096,4096))
    for k,(source,mean,sat) in enumerate(materials):
        image=Image.open(out/(source+('_P.png' if packed else '.png')))
        a=np.array(image.convert('RGB').resize((960,960),Image.Resampling.LANCZOS),np.float32)
        if not packed:
            gray=a[:,:,:1]*.27+a[:,:,1:2]*.59+a[:,:,2:3]*.14
            a=(a*sat+gray*(1.-sat))*(mean/np.mean(gray))
        a=np.pad(a,((32,32),(32,32),(0,0)),mode='wrap')
        m.paste(Image.fromarray(np.uint8(np.clip(a,0,255))),((k%4)*1024,1024*(k//4)))
    m.save(out/('Estate'+('_P' if packed else '')+'.png'),compress_level=2)
    if not packed:
        m.resize((960,960),Image.Resampling.LANCZOS).save(root/'QA/estate.jpg',quality=95)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2) as q: list(q.map(prepare,add))
    for p in (False,True): assemble(p)
