"""One draw whenever the intact hotel is only a distant landmark.
The balcony bands, stair drums and louvres keep their silhouette. Corridor
voids, shutters and the open doors remain visible behind the tinted panes.
"""
from guestroom import *

def include(m):
    if not m.proxy:return False
    return not m.name.startswith(('HotelRoom','HotelDrum','HotelLanding','HotelColumns','HotelTruss','HotelMural'))
def bays(L):
    for k in range(1,5):
        h=HEIGHT
        for s in (-1,1):
            if k==4 and s>0:continue
            for i in range(5):
                p,yaw=pose(k,s,i);no=localnum(k,s,i)
                with L.at(p,angles=(0,0,yaw)):
                    L.rect((1073,-294,h*.5),112,h,IVORY)
                    L.rect((1073,311,h*.5),138,h,IVORY)
                    L.rect((1073,2,296),480,64,CAST)
                    L.rect((796,-365,h*.5),1064,h,CAST,Y,two=True)
                    L.rect((248,-191,h*.5),378,h,IVORY,X)
                    L.rect((248,289,h*.5),180,h,IVORY,X)
                    L.rect((248,99,288),202,80,IVORY,X)
                    y=v([-380,0,380])
                    x=balcony(y,k,i);a=xyz(x,y,0.)
                    z=82 if i%2 else 77
                    L.grid([a,a+Z*z],IVORY)
                    L.grid([a+Z*z,a-X*35+Z*z],IVORY)
                    L.grid([a-X*35+Z*z,a-X*35],CAST)
                    L.grid([a+X*3+Z*5,a+X*3+Z*14],TILE)
                    w=232 if no%4==2 else (91 if (k+i)%2 else 171)
                    xshade=1176 if no%3 else 1266
                    L.rect((xshade,-350+w*.5,162),w,321,accent(k,s,i),X,two=True)
                    L.rect((1330,-365,h*.5),46,h,TERRA,X)
                    if (k,s,i) in ((2,1,1),(3,-1,3),(1,1,3)):
                        L.skin((balcony(0,k,i)+21,0,12),624,156,'title' if k==1 else 'rescue')
def drums(L):
    outline=v(wingpath())
    for s in (-1,1):
        with L.at(angles=(0,0,0 if s==1 else 180)):
            # Full-height curved corners plus the slotted inner floor.
            for k,z in enumerate(ZONES):
                h=99 if k==5 else ZONES[k+1]-z
                floor=xyz(outline[:,0],outline[:,1],z-28)
                if k==0 or k==5:
                    L.face(floor+Z*28,QUAY,Z)
                    L.face(floor,IVORY,-Z)
                else:L.skin((0,2120,z),1656,424,QUAY,Z,Y)
                edge=np.concatenate([floor,floor[:1]],axis=0)
                L.grid([edge,edge+Z*28],IVORY)
                a=floor+Z*28
                for c in [a[1:7],np.concatenate([a[7:],a[:1]],axis=0)]:
                    r=c+Z*h
                    L.grid([c,r],IVORY)
                for side in (-1,1):
                    if k<5:
                        L.skin((848*side,2167,z+h*.5),417,h-43,BRICK,X*side)
                        for y in [2026,2176,2326]:
                            L.skin((865*side,y,z+h*.5),38,h-17,TERRA,X*side)
                    L.skin((763*side,2593,z+h*.5),229,h,CAST,unit(X*side+Y))
                xend=444 if k==0 else 646
                w=xend+646;cx=646-w*.5
                L.skin((-cx,2682,z+43),w,86,IVORY,Y)
                L.skin((-cx,2694,z+34),w,28,TILE,Y)
                if k<5:
                    L.skin((-cx,2683,z+h-39),w,78,CAST,Y)
                    L.skin((-cx,2681,z+h*.5),w,h-119,CLAY,Y)
                    for x in np.linspace(-620,xend-24,12):
                        L.skin((x,2694,z+h*.5),23,h-134,COFFEE,Y)
                if k==0:L.skin((546,2673,z+h-66),213,132,IVORY,Y)
    for side in (-1,1):
        for d in (-1,1):
            L.skin((751*d,side*2266,ROOFZ+151),493,279,BRICK,X*d)
        L.skin((0,side*2671,ROOFZ+178),1310,164,TERRA,Y*side)
    L.skin((3524,0,454),747,88,'title')
    L.skin((-2600,0,1.43),997,249,'mural',Z,X)
def lightshed(L):
    # Retain legibility of the extraction pad from the insertion flight.
    L.skin(v(HELIPAD)+Z*1.1,1802,1802,'pad',Z,Y)
    for x in [-724,736]:
        for y in [-1575,-489,408,1615]:
            L.rect((x,y,212),65,424,CAST,X,two=True)
    for p,r in [((-3072,1742,COURT+249),176),((-2489,1788,COURT+249),176),((-3527,-893,COURT+249),152)]:
        L.disc(p,r,CLAY if p[0]==-3072 else TEAL,Z,8,up=X)
        L.rect(v(p)-Z*122,14,244,STEEL,X,two=True)
def shell():
    group=Rooms(2)
    L=group.piece('Silhouette')
    bays(L);drums(L);lightshed(L)
    return L
