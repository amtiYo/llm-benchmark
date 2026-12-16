"""Original Riptide dockyard stencil lettering and panel markings.

The single-line paths are drawn on a 6 x 10 drafting grid with clipped corners.
Each bend creates a mitered strip so signage remains independent of texture sizes.
"""
from functools import lru_cache
from math import hypot
from forge import *

# Decimal points in the Y coordinate use A = 10.
GLYPHS = {
    '0':'10 01 09 1A 5A 69 61 50 10|02 68',
    '1':'18 3A 30|10 50',
    '2':'08 09 1A 5A 69 67 03 00 60',
    '3':'09 1A 5A 69 66 55 25|55 64 61 50 10 01',
    '4':'6A 60|3A 04 03 63',
    '5':'6A 0A 05 54 63 61 50 10 01',
    '6':'69 5A 2A 08 01 10 50 61 64 55 05',
    '7':'0A 6A 69 20',
    '8':'15 06 09 1A 5A 69 66 55 15 04 01 10 50 61 64 55',
    '9':'01 10 40 62 69 5A 1A 09 06 15 65',
    'A':'00 2A 4A 60|13 53',
    'B':'05 55 66 69 5A 0A 00 50 61 64 55',
    'C':'68 69 5A 1A 09 01 10 50 61 62',
    'D':'00 0A 4A 68 62 40 00',
    'E':'6A 0A 00 60|05 45',
    'F':'6A 0A 00|05 45',
    'G':'68 69 5A 1A 09 01 10 50 61 65 35',
    'H':'0A 00|6A 60|05 65',
    'I':'1A 5A|3A 30|10 50',
    'J':'0A 6A 61 50 10 01 02',
    'K':'0A 00|04 6A|25 60',
    'L':'0A 00 60',
    'M':'00 0A 36 6A 60',
    'N':'00 0A|09 61|60 6A',
    'O':'10 01 09 1A 5A 69 61 50 10',
    'P':'00 0A 5A 69 66 55 05',
    'Q':'20 01 09 1A 5A 69 62 40 20|33 60',
    'R':'00 0A 5A 69 66 55 05|25 60',
    'S':'68 69 5A 1A 09 07 16 54 63 61 50 10 01 02',
    'T':'0A 6A|3A 30',
    'U':'0A 01 10 50 61 6A',
    'V':'0A 20 40 6A',
    'W':'0A 10 35 50 6A',
    'X':'0A 60|6A 00',
    'Y':'0A 35 6A|35 30',
    'Z':'0A 6A 00 60',
    '-':'15 55',
    '+':'35 38|35 32|05 65',
    '/':'10 5A',
    '.':'30 31',
    ' ':'',
}

def normalized(a,b):
    x,y = b[0]-a[0],b[1]-a[1]
    d = hypot(x,y)
    return x/d,y/d

@lru_cache(maxsize=256)
def strips(glyph,weight):
    polygons=[]
    for layer,path in enumerate(GLYPHS[glyph].split('|')):
        points=[(int(u),int(v,16)) for u,v in path.split()]
        if not points:
            continue
        closed=(points[0]==points[-1])
        edge=None
        for i,p in enumerate(points):
            backward = points[i-1] if i>0 else points[-2] if closed else None
            forward = points[i+1] if i<len(points)-1 else points[1] if closed else None
            before=normalized(backward,p) if backward else normalized(p,forward)
            after=normalized(p,forward) if forward else normalized(backward,p)
            x,y=before[0]+after[0],before[1]+after[1]
            den=max(.42,x*before[0]+y*before[1])
            dy,dz=-y*weight/(den*2),x*weight/(den*2)
            u,v=p
            cap = (1 if forward is None else -1 if backward is None else 0)*weight*.46
            u,v=u+cap*before[0],v+cap*before[1]
            nxt=((u+dy,v+dz),(u-dy,v-dz))
            if edge:
                a,b,c,d=edge[0],edge[1],nxt[1],nxt[0]
                polygons.append((layer,(a,b,c,d)))
            edge=nxt
    return polygons

def turn(p,q,v):
    return (q[0]-p[0])*(v[1]-p[1])-(q[1]-p[1])*(v[0]-p[0])

def halfplane(poly,a,b,sign):
    """Clip a convex polygon against one oriented straight edge."""
    dst=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        dp=sign*turn(a,b,p)
        dq=sign*turn(a,b,q)
        if dp>=-1.e-9:
            dst.append(p)
        if dp*dq<0 and min(abs(dp),abs(dq))>1.e-9:
            t=dp/(dp-dq)
            dst.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
    return dst

def uncovered(poly,tri):
    """The convex fragments left over after cutting a CCW triangle out."""
    inside=poly
    result=[]
    for a,b in zip(tri,tri[1:]+tri[:1]):
        shape=halfplane(inside,a,b,-1)
        keep=halfplane(inside,a,b,1)
        if len(keep)<3:
            # The face was already outside. Keep its topology intact.
            return [poly]
        if len(shape)>=3:
            result.append(shape)
        inside=keep
    return result

@lru_cache(maxsize=512)
def filled_glyph(letter,weight):
    """Flatten the mitres into a single layer of paint without z-fighting.

    Every new stroke has the coverage of previous strokes cut out before
    its triangles are emitted. Coordinates are kept on the drafting grid
    until the last step, even for the small labels on the meter boxes.
    """
    coverage=[]
    triangles=[]
    for layer,(a,b,c,d) in strips(letter,weight):
        for tri in ((a,b,c),(a,c,d)):
            if turn(*tri)<0:
                tri=tri[::-1]
            if turn(*tri)<1.e-8:
                continue
            parts=[list(tri)]
            for existing in coverage:
                parts=[q for poly in parts for q in uncovered(poly,existing)]
                if not parts:
                    break
            coverage.append(tri)
            for poly in parts:
                for i in range(1,len(poly)-1):
                    u,v,w=poly[0],poly[i],poly[i+1]
                    edge=max(math.dist(u,v),math.dist(v,w),math.dist(u,w))
                    if abs(turn(u,v,w))>max(.00012,.00091*edge):
                        triangles.append((u,v,w))
    return triangles

def text(g,x,y,z,word,h,m,weight=1.48,tracking=2.8,stretch=1.,slant=0):
    """Centered on the supplied yz point. h is nominal cap height in metres."""
    word=word.upper()
    unit=h*.1
    stride=6+tracking
    left=-.5*(len(word)*stride-tracking)
    for i,letter in enumerate(word):
        for tri in filled_glyph(letter,weight):
            yz=[(y+unit*(u+stride*i+left+slant*(v-5))*stretch,z+(v-5)*unit) for u,v in tri]
            g.ink(x,yz,m)

def plate(g,x,y,z,code,width=.45,height=.22,body=INK,mark=IVORY):
    g.box((x-.009,y,z),(.018,width,height),body,.005)
    x-=.0215
    if g.near:
        h=min(.34*height,.74*width/len(code))
        text(g,x,y,z+.145*height,code,h,mark)
        g.sign(x,y,z-.11*height,width*.82,height*.028,mark)
        for i in range(13):
            w=width*(.008+.015*noise(i,5))
            g.sign(x,y+(i-6)*width*.057,z-.258*height,w,height*.19,mark)

def arrow(g,x,y,z,w,h,m):
    g.ink(x,[(y-w*.5,z+h*.22),(y+w*.1,z+h*.22),(y+w*.1,z-h*.22),(y-w*.5,z-h*.22)],m)
    g.ink(x,[(y+w*.1,z+h*.5),(y+w*.5,z),(y+w*.1,z-h*.5)],m)
