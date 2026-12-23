"""Off-line clearance checks over representative vehicle aim limits."""
from apc import *
from PIL import Image,ImageDraw
def turret_test():
    from assemble import parts
    out=Image.new('RGB',(1536,864))
    d=ImageDraw.Draw(out)
    for row,eye in enumerate((V(13,-31,96),V(32,-46,108),V(54,-37,104))):
        for col,aim in enumerate((-12,0,40)):
            items=[('APC',O),('APCTurret',TURRET),('APCGun',TURRET+PIVOT,(Y,-aim))]
            with parts(items) as src:
                im=view('test',src,TURRET+eye,TURRET+eye+rot(X,Y,-aim)*500,fov=79,size=(512,288),samples=2)
            out.paste(im,(col*512,row*288))
            d.text((col*512+7,row*288+7),f'{eye}   {aim}°',fill='black')
    out.save(WORK/'aim.png')
if __name__=='__main__':turret_test()
