from library import *
from PIL import Image,ImageDraw
import OpenEXR, numpy as np
def hdr(path):
    with OpenEXR.File(str(path)) as exr:return next(iter(exr.channels().values())).pixels[:,:,:3].astype(np.float32)
if __name__=='__main__':
    out=Image.new('RGB',(1400,6*190));c=ImageDraw.Draw(out)
    for i,k in enumerate(SKIES):
        a=hdr(maps(k,['hdri'])['hdri']);a=a[:a.shape[0]//2];a=a/np.median(a)
        a=np.clip(a*.45,0,None);a=a/(a+.6)
        b=Image.fromarray(((a**(1/2.2))*255).astype('uint8')).resize((698,167))
        u,v=i%2*700,i//2*190;out.paste(b,(u,v));c.text((u+2,v+170),k)
    out.save(CACHE/'skies.jpg',quality=90)
    out=Image.new('RGB',(1100,4*290));c=ImageDraw.Draw(out)
    for i,k in enumerate(SURFACES+TERRAIN):
        b=Image.open(maps(k)['Diffuse']).convert('RGB').resize((274,265));u,v=i%4*275,i//4*290
        out.paste(b,(u,v));c.text((u+2,v+270),k)
    out.save(CACHE/'textures.jpg',quality=90)
