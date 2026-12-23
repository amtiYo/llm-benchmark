"""Generate compact offline contact sheets for the armory and supply pickups."""
from pose import *
from gear import pickups_preview
titles=['KESTREL R4','MARLIN D82','VELA-9','P-45','SABLE AT','ATLAS L6','GANNET 12','PEREGRINE M93']
def gallery():
    w=600;h=338
    sheet=Image.new('RGB',(3*w,len(keys)*h),(16,19,21));drawer=ImageDraw.Draw(sheet)
    f=font(23)
    for i,k in enumerate(keys):
        for j,t in enumerate((0.,.45,-1.)):
            if j<2:out=render_pose(k,inspect=t,size=(w-2,h-2),aa=2)
            else:out=render_pose(k,aim=.77 if k=='Bolt' else 1.,size=(w-2,h-2),aa=2)
            sheet.paste(out,(j*w,i*h))
        drawer.text((16,i*h+12),titles[i],font=f,fill='white',stroke_width=1,stroke_fill='black')
    sheet.save(CACHE/'field.jpg',quality=96)

if __name__=='__main__':
    gallery();pickups_preview()
