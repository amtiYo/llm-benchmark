"""Meteorology site layout shared by the generator and the Blender preview."""
from math import cos,sin,radians

# Site origins and relative yaw. Independent accessories have their own
# model key so that the match can place and retire them at weather cues.
BUILDINGS={
    'apex':((-8.5,20.5,0.),90.,[24,24,25]),
    'forecast':((5.5,-19.25,0.),-90.,[21,31,13]),
    'sonde':((-22.5,-18.75,0.),-90.,[15,15,13]),
    'gauge':((19.5,18.5,0.),90.,[17,18,16]),
}
ACCESSORIES={
    'radar':('apex',5,(0.,0.,24.86),[23,23,21]),
    'cups':('gauge',1,(2.823,3.713,15.08),[3,3,1]),
    'aerostat':('sonde',0,(0.,3.744,1.553),[5,5,10]),
}
PLOTS={k:v[-1] for table in (BUILDINGS,ACCESSORIES) for k,v in table.items()}


def preview_site(layout,key,campus=False,bearing=-19.,lift=0.):
    """Build the Blender job list in any one building's local coordinates."""
    (ox,oy,oz),axis,_=BUILDINGS[key]
    def rotate(x,y,angle):
        u,v=cos(radians(angle)),sin(radians(angle))
        return x*u-y*v,x*v+y*u
    jobs=[]
    for host,((x,y,z),yaw,_) in BUILDINGS.items():
        if host not in layout or (host!=key and not campus):continue
        u,v=rotate(x-ox,y-oy,-axis)
        heading=yaw-axis
        jobs.extend((part['mesh'],(u,v,z-oz),heading) for part in layout[host]['parts'])
        for name,(parent,slot,(a,b,c),_) in ACCESSORIES.items():
            if parent!=host or name not in layout:continue
            dx,dy=rotate(a,b,heading)
            p=(u+dx,v+dy,z-oz+c+(lift if name=='aerostat' else .0))
            angle=heading+(bearing if name=='radar' else .0)
            jobs.extend((part['mesh'],p,angle) for part in layout[name]['parts'])
    return jobs
