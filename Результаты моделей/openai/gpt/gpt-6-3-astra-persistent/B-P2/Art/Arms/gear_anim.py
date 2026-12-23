"""Offline sampling and visual verification of the same poses used in the engine."""
from pose import *
gear_modes=['fall','chute','swim','throw','med','plate','vault','radio','glasses']
gear_params=['time','phase','blend','forward','side','lookx','looky','step','hold','short']
anim.gear_model.restype=ctypes.c_char_p
def gear_pose(key,**kw):
    state=np.array([gear_modes.index(key)]+[kw.get(k,1. if k=='blend' else 0.) for k in gear_params],dtype=np.float32)
    out=np.empty(69,dtype=np.float64)
    anim.sample_gear(ptr(state.ctypes.data),ptr(out.ctypes.data))
    return out[:60].reshape(5,4,3),out[60:].reshape(3,3)
def gear_render(key,name='sample',size=(800,450),aa=1,**kw):
    matrices,sockets=gear_pose(key,**kw)
    transformed=[]
    for j in range(5):
        mod=anim.gear_model(gear_modes.index(key),j)
        if mod==None:continue
        mod=mod.decode('utf-8')
        if not mod in assets:assets[mod]=read(mod)
        vertices,indices=assets[mod]
        v=vertices.copy();p=matrices[j,0];m=matrices[j,1:]
        v['p']=v['p']@m+p;v['n']=v['n']@m;transformed.append((v,indices))
    d=merge(transformed)
    return render(d,name,size=size,aa=aa,fov=77.)
def gear_sheet(key,param,values,name=None,size=(448,252),cols=3,aa=1,**kw):
    im=Image.new('RGB',(size[0]*cols,size[1]*math.ceil(len(values)/cols)),(31,35,36))
    dr=ImageDraw.Draw(im);f=font(18)
    for j,a in enumerate(values):
        frame=gear_render(key,size=size,aa=aa,**{**kw,param:a})
        x,y=(j%cols)*size[0],(j//cols)*size[1]
        im.paste(frame,(x,y));dr.text((x+9,y+8),f'{param}  {a:.3f}',font=f,fill='white',stroke_width=1,stroke_fill='black')
    path=CACHE/((name or key+param)+'.jpg')
    im.save(path,quality=94)
    return im
if __name__=='__main__':
    import sys
    for key in sys.argv[1:] or gear_modes:
        if key in ['fall','chute']:
            gear_sheet(key,'time',[0,.47,.97],forward=.3,side=.6)
        elif key=='swim':
            gear_sheet(key,'step',np.arange(12)*tau/12,forward=1.)
        elif key=='throw':
            gear_sheet(key,'phase',[.12,.21,.272,.356,.493,.568,.598,.619,.621,.672,.741,.82])
        elif key=='radio':
            gear_sheet(key,'phase',[.106,.151,.208,.252,.291,.331,.397,.554,.611,.666,.743,.867])
        elif key=='glasses':
            gear_sheet(key,'blend',[.14,.216,.271,.33,.41,.486,.551,.601,.665,.711,.773,.831])
        elif key=='vault':
            gear_sheet(key,'phase',[.197,.26,.312,.388,.47,.53,.59,.614,.678])
        else:
            gear_sheet(key,'phase',[.17,.23,.27,.325,.396,.47,.564,.633,.698,.737,.793,.843])
