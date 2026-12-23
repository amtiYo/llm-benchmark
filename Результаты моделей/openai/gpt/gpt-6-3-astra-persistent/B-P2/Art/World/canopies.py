from grove import *
def flatten():
    cache=root/'.local/tmp'
    exe=cache/'flatten'
    subprocess.run(['clang++','-std=c++17','-O3',str(art/'flatten.cpp'),'-o',str(exe)],check=True)
    branches=cache/'branches.raw'
    woodtex=cache/'woodtex.raw'
    result=cache/'bill.raw'
    branches.write_bytes(Image.open(out/'Branches.png').convert('RGBA').tobytes())
    woodtex.write_bytes(Image.open(out/'Trunk.png').convert('RGBA').tobytes())
    atlas=Image.new('RGBA',(4096,2048))
    for k,name in enumerate(names):
        bwm=models/('Grove'+name+'.bwm')
        data=bwm.read_bytes()
        n=struct.unpack_from('<I',data,4)[0]
        pts=np.ndarray((n,3),'<f4',buffer=data,offset=12,strides=(52,4))
        r=float(abs(pts[:,:2]).max())*1.04
        lo=float(pts[:,2].min())-4
        hi=float(pts[:,2].max())*1.02
        midz=lo+(hi-lo)*(.72 if k!=5 else .6)
        bill=Mesh()
        for v in range(3):
            lower=lo if v<2 else -r
            height=hi-lo if v<2 else 2*r
            subprocess.run([str(x) for x in [exe,branches,woodtex,bwm,v,r,lower,height,result]],check=True)
            pic=Image.frombytes('RGBA',(1536,1536),result.read_bytes()).resize((512,512),Image.Resampling.LANCZOS)
            pic=fill_page(pic)
            atlas.paste(pic,(512*k,512*v))
            horiz=[Y,-X,X][v]
            up=[Z,Z,Y][v]
            for i in range(2):
                for j in range(2):
                    corners=[];normals=[];tex=[]
                    for u,l in [(0,0),(1,0),(1,1),(0,1)]:
                        x=(i+u)*.5;y=(j+l)*.5
                        p=horiz*r*(x*2-1)+up*(lower+y*height)
                        if v==2: p+=Z*midz
                        corners.append(p)
                        tex.append(((k+x)*.125,(v+1-y)*.25))
                        normals.append(unit((p-Z*midz)*V(1,1,.57)+Z*(r*.93)))
                    bill.face(corners,(248,249,250),(2,0,0,.7),tex,normals)
        # On steep slopes the thin alpha-clipped trunk can disappear in the
        # lower mips. Retain the stem as a short solid taper below the crown.
        if k<6:
            lean = horizontal(random.Random(523+k).uniform(0,tau))*[50,179,73,56,94,15][k]
            z=[990,740,871,371,518,819][k]
            radius=[37,32,42,26,32,19][k]
            bill.tube([-Z*135,lean*.41+Z*z*.47,lean+Z*z],[radius*1.23,radius*.98,radius*.58],
                      [(160,156,150),(203,198,193),(213,211,201)],f=(0,0,.33,.7),sides=4,cap=False)
        bill.save('Grove'+name,2)
    atlas.save(out/'Canopies.png',compress_level=2)
    small=atlas.crop((0,0,4096,1536)).resize((1920,720),Image.Resampling.LANCZOS)
    test=Image.new('RGB',small.size,(164,174,183))
    test.paste(small,mask=small.getchannel('A'))
    test.save(root/'QA/trees.jpg',quality=94)
if __name__=='__main__':flatten()
