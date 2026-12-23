"""Generate Mediterranean foliage. All branches, individual blades and seed heads are drawn here."""
from mesh import *
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import distance_transform_edt
rng=random.Random(966)
rnd=rng.uniform
pick=rng.choice
out=root/'Art/Surfaces/Ready'
N=1024
def xy(p,a,s):
    return p[0]+s*sin(a),p[1]-s*cos(a)
def rod(p,q,w,c):
    draw.line((*p,*q),fill=(*c,255),width=max(1,int(w)))
def arc(p,a,span,bend,count):
    knots=[p]
    for j in range(count):
        theta=a+bend*(j-.5*count)/count+rnd(-.07,.07)
        p=xy(p,theta,span/count)
        knots.append(p)
    return knots
def line(points,weight,c0,c1,minsize=1.):
    for i,(p,q) in enumerate(zip(points,points[1:])):
        k=i/(len(points)-1)
        c=tuple(int(a*(1-k)+b*k) for a,b in zip(c0,c1))
        rod(p,q,weight*(1-k)**.71+minsize,c)
def leaf(p,ang,span,width,c):
    tip=xy(p,ang+rnd(-.13,.13),span)
    mid=xy(p,ang,span*.53)
    for sign,fac in [(1,1.),(-1,rnd(.68,1.22))]:
        a=ang+sign*pi/2
        poly=[p,xy(xy(p,ang,span*.38),a,width*.45),xy(xy(p,ang,span*.67),a,width*.42),tip,mid]
        draw.polygon(poly,fill=(*tint(c,fac),255))
    if width>5:
        rod(p,xy(p,ang,span*.64),.8,tint(c,1.3))
def pine(p,a,span,shade,level):
    b=arc(p,a,span,rnd(-.65,.65),10)
    bark=tint((105,84,53),shade)
    line(b,span*.024,bark,tint(bark,1.2))
    if level:
        for i in [3,4,5,6,6,7,8,9,10]:
            sign=(-1)**i
            if i==6: sign=pick([-1,1])
            pine(b[i],a*.78+sign*rnd(.46,1.16),span*rnd(.26,.65)*(1-i*.026),shade*rnd(.64,1.15),level-1)
    else:
        green=pick([(78,98,50),(84,93,37),(65,86,52),(74,86,45),(86,103,63)])
        k=rnd(.86,1.12)*shade
        for i in range(3,11):
            p=b[i]
            w=min(64,span*.53+7)
            for j in range(12):
                c=tint(green,k*rnd(.68,1.32)*(.76+i*.041))
                rod(xy(p,rnd(0,tau),rnd(0,7)),xy(p,a+rnd(-1.68,1.68),w*rnd(.41,1.25)),rnd(1.25,4.1),c)
def bough(p,a,span,shade,level,kind):
    b=arc(p,a,span,rnd(-.52,.52),12)
    bark=tint((87,72,48),shade)
    line(b,span*(.019 if kind<2 else .012),bark,tint(bark,1.38))
    if level>0:
        for i in [3,4,5,6,8,9,10,11,12]:
            ang=((-1)**i)*rnd(.4,1.19)+a*.7
            scale=rnd(.28,.65)*(1.-i*.029)
            bough(b[i],ang,span*scale,shade*rnd(.72,1.17),level-1,kind)
    else:
        if kind==0: base=pick([(101,113,72),(112,124,80),(134,144,107),(116,127,81),(105,123,88)])
        elif kind==1:base=pick([(86,96,44),(79,105,47),(79,87,42),(99,108,46),(109,112,51)])
        else:base=pick([(72,95,51),(92,109,66),(74,87,49),(67,102,58)])
        for i in range(2,13):
            for sign in [1,-1]:
                theta=a+sign*rnd(.32,1.23)
                k=rnd(.65,1.32)*shade*(.67+i*.036)
                ln=rnd(23,50)
                leaf(b[i],theta,ln,(ln*rnd(.12,.27) if kind==0 else ln*rnd(.22,.44)),tint(base,k))
def spray(kind):
    global draw
    page=Image.new('RGBA',(N,N));draw=ImageDraw.Draw(page)
    for group in range(2):
        q=(512+rnd(-32,32),1002)
        theta=(group-.5)*.81+rnd(-.19,.17)
        if kind==0:
            pine(q,theta,rnd(503,590),[.89,1.13][group],2)
        else:
            bough(q,theta,rnd(460,594),[.93,1.11][group],2,kind-1)
    return page
def tuft(which):
    global draw
    page=Image.new('RGBA',(N,N));draw=ImageDraw.Draw(page)
    palette=[
        [(111,120,56),(147,139,73),(148,153,76),(115,119,51),(163,140,66)],
        [(183,148,74),(189,171,105),(184,151,82),(138,122,61),(153,138,87)],
        [(119,141,52),(97,114,50),(116,122,45),(78,98,37),(137,140,66)],
        [(110,116,62),(107,113,56),(123,124,46),(140,118,66)],
        [(100,115,60),(110,121,55),(134,136,68),(156,154,89)]
    ][which]
    # Clustered, curling blades, taller stalks with barb-like seed heads and islands of wildflowers.
    for j in range(22 if which!=4 else 10):
        x=rnd(125,890)
        k=rnd(.62,1.09)*(1-abs(x-512)*.00057)
        shade=rnd(.64,1.15)
        for i in range(rng.randint(10,25) if which!=3 else 7):
            p=(x+rnd(-55,55),rnd(891,1012))
            a=rnd(-.48,.46)+.1
            color=pick(palette)
            if i==0 and which in (0,1,3):
                pts=arc(p,a*.57,rnd(698,877)*k,a*.35,14)
                line(pts,3,tint(color,.57),tint(color,1.27),1.2)
                for kk in range(15):
                    o=xy(pts[-1],a*.7,kk*6-65)
                    b=a*.73+(-1)**kk*rnd(.26,.72)
                    leaf(o,b,rnd(18,39),7,tint((194,174,113),rnd(.68,1.23)))
                    rod(o,xy(o,b,rnd(45,76)),1,(199,179,128))
            elif which==4 and i<6:
                pts=arc(p,a*.75,rnd(485,866)*k,rnd(-.5,.5),12)
                line(pts,4,tint(color,.51),tint(color,.85),1.7)
                for kk in range(2,11):
                    leaf(pts[kk],a+(-1)**kk*rnd(.4,1.5),rnd(51,138)*k,rnd(8,25),tint(color,rnd(.64,1.18)))
                white=pick([(223,198,129),(249,238,215),(228,201,76)])
                for kk in range(11):
                    o=xy(pts[-1],rnd(0,tau),rnd(2,33))
                    w=rnd(3,10)
                    draw.ellipse([o[0]-w,o[1]-w,o[0]+w,o[1]+w],fill=(*tint(white,rnd(.68,1.14)),255))
            else:
                ln=rnd(199,735)*k
                pts=arc(p,a,ln,1.9*a+rnd(-.5,.5),13)
                w=rnd(4,17) if which!=2 else rnd(7,28)
                line(pts,w,tint(color,.41*shade),tint(color,shade*rnd(.91,1.51)))
                if i%2==0:
                    for side in (-1,1):
                        angle=a+side*rnd(.35,1.11)
                        line(arc(pts[3],angle,ln*rnd(.19,.62),.65*angle,6),w*.58,tint(color,.65*shade),tint(color,1.1*shade))
    return page
def fill_page(page):
    # Extend true leaf colors under transparent texels to keep mips from blackening.
    data=np.array(page,dtype=np.uint8)
    dark=data[:,:,3]==0
    idx=distance_transform_edt(dark,return_distances=False,return_indices=True)
    data[dark,:3]=data[idx[0][dark],idx[1][dark],:3]
    return Image.fromarray(data)
def pad(page):
    box=page.getbbox()
    p=page.crop(box).resize((994,994),Image.Resampling.LANCZOS)
    tex=Image.new('RGBA',(1024,1024))
    tex.paste(p,(15,15))
    return tex
def conservative(page):
    # Thicken branch ends just enough to survive a 2-to-1 reduction
    alpha=page.getchannel('A')
    page=fill_page(page)
    page.putalpha(Image.blend(alpha,alpha.filter(ImageFilter.MaxFilter(3)),.099))
    return page
def generate():
    img=Image.new('RGBA',(4096,2048))
    for k in range(4):
        page=conservative(pad(spray(k)))
        img.paste(page,(k*1024,0))
    for k in range(8):
        page=conservative(pad(tuft([0,1,2,4,3,2,0,1][k])))
        img.paste(page.resize((512,512),Image.Resampling.LANCZOS),((k%4)*512,1024+(k//4)*512))
    for k in range(2):
        img.paste(conservative(pad(spray(k))),(2048+k*1024,1024))
    img.save(out/'Branches.png',compress_level=2)
    small=img.resize((1440,720),Image.Resampling.LANCZOS)
    test=Image.new('RGB',small.size,(147,152,152))
    test.paste(small,mask=small.getchannel('A'))
    test.save(root/'QA/Leaves.jpg',quality=94)
if __name__=='__main__':generate()
