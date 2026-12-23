"""Joint AO bake and mesh export. Outputs remain staged until --publish."""
from assembly import *
from check import measure
from tailor import VERT
import argparse,struct,shutil

def targets(level,publish):
    if publish:return OUT if level==0 else LOD
    dest=ART/'proof';dest.mkdir(exist_ok=True)
    return dest
def stage(g,work,publish=False,shade=True,prior=None):
    verts=[];indices=[];pieces=[];offset=0
    if prior:assert list(g.parts)==list(prior.parts)
    for k,L in g.parts.items():
        p=work/(k+'.src')
        assert L.records and 1<=len(L.boxes)<=10,(k,len(L.boxes))
        if prior:
            prev=prior.parts[k]
            assert len(prev.boxes)==len(L.boxes),(k,len(prev.boxes),len(L.boxes))
            for lhs,rhs in zip(prev.boxes,L.boxes):
                for a,b in zip(lhs,rhs):assert np.allclose(a,b),k
        L.write(p)
        r,f=load(p)
        pieces.append((L,len(r),f))
        verts.append(r);indices.append(f+offset)
        offset+=len(r)
    vert=np.concatenate(verts);tri=np.concatenate(indices)
    if shade:
        combined=work/'shell.bwm';dst=work/'occlusion.bwm'
        with open(combined,'wb') as fp:
            fp.write(struct.pack('<4sII',b'BWM1',len(vert),tri.size))
            vert.tofile(fp);tri.astype('<u4').tofile(fp)
        subprocess.run([str(PEOPLE/'bake'),str(combined),str(dst),'34',
                        str([.38,.29,.12][g.level]),str([57,33,19][g.level])],check=True)
        with open(dst,'rb') as fp:
            fp.seek(12)
            vert=np.fromfile(fp,VERT,len(vert))
    offset=0;proxy=[]
    for part,size,f in pieces:
        suffix='' if part.hi else '_'+str(g.level)
        target=targets(g.level,publish)/(part.name+suffix+'.bwm')
        r=vert[offset:offset+size]
        saveRaw(r,f,work,target)
        if part.front:proxy.append((r,f))
        offset+=size
    if g.level==2:
        offsets=np.cumsum([0]+[len(r) for r,f in proxy])
        pv=np.concatenate([r for r,f in proxy])
        pt=np.concatenate([f+o for (r,f),o in zip(proxy,offsets)])
        saveRaw(pv,pt,work,targets(0,publish)/(g.proxy+'.bwm'))
        print(g.proxy,len(pt),'triangles')
    print(g.key,'level',g.level,len(g.parts),'pieces',len(tri),'triangles',flush=True)
def saveRaw(vert,tri,work,target):
    new=work/target.name
    with open(new,'wb') as fp:
        fp.write(struct.pack('<4sII',b'BWM1',len(vert),tri.size))
        vert.tofile(fp);tri.astype('<u4').tofile(fp)
    measure(new)
    if not target.exists() or new.read_bytes()!=target.read_bytes():os.replace(new,target)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('keys',nargs='*')
    parser.add_argument('--shell',action='store_true')
    parser.add_argument('--publish',action='store_true')
    parser.add_argument('--no-ao',action='store_true')
    parser.add_argument('--level',type=int,default=-1)
    parser.add_argument('--atlas',action='store_true')
    parser.add_argument('--header-only',action='store_true')
    args=parser.parse_args()
    if args.atlas:printshop.generate()
    if args.publish:
        assert not args.shell and not args.no_ao and args.level==-1
    assert args.no_ao or args.header_only or (PEOPLE/'bake').exists()
    groups=[]
    for trade in SHOPS:
        if args.keys and trade.key not in args.keys:continue
        with tempfile.TemporaryDirectory(dir=ART) as work:
            prior=None
            levels=[2,1,0] if args.level<0 else [args.level]
            if args.header_only:levels=[2]
            for k in levels:
                group=build(trade,k,args.shell)
                if not args.header_only:stage(group,Path(work),args.publish,not args.no_ao,prior)
                prior=group
            groups.append(group)
    if args.publish and not args.keys:
        from placement import header
        header(groups)
    assert groups
if __name__=='__main__':main()
