"""Contact sheets of the M93 cycle, with and without a round still in the box."""
from pose import *
def sheet(empty=False,ads=True,output='boltcycle'):
    w,h=416,234
    times=[0,.092,.147,.185,.213,.263,.315,.373,.442,.47,.526,.58,.631,.691,.747,.793,.843,.884,.937,1.08]
    out=Image.new('RGB',(4*w,5*h))
    dr=ImageDraw.Draw(out)
    for k,t in enumerate(times):
        aim=clamp(1.-(t-.102)*6.391)+clamp((t-.856)*4.37) if ads else 0
        aim=aim*aim*(3.-2*aim)
        frame=render_pose('Bolt','cycling',size=(w,h),aa=1,aim=aim,shot=t,time=t+.68,empty=empty)
        x=k%4*w;y=k//4*h
        out.paste(frame,(x,y));dr.text((x+9,y+8),f'{t:.3f}s',font=font(18),fill='white',stroke_width=1,stroke_fill='black')
    out.save(CACHE/(output+'.jpg'),quality=94)
if __name__=='__main__':
    sheet()
    sheet(empty=True,ads=False,output='boltopen')
