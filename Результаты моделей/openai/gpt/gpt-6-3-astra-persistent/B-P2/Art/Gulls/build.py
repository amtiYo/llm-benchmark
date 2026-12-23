"""Publish original birds and assemble distant silhouettes from runtime poses."""
from pinions import *
import tempfile,argparse
sys.path.insert(0,str(HERE.parent/'Props'))
from check import measure
from PIL import Image

def parts(low=False):
    alls=[torso(low),head(low),feet(low),folded(low)]
    for s in (-1,1):
        alls+=[panel(low,s),outer(low,s)]
    return {p.name:p for p in alls}
def distant():
    pieces=parts(True)
    out={}
    for i in range(32):
        rows=subprocess.check_output([str(HERE/'inspect'),'frame',str(i)]).decode().splitlines()
        if not rows:break
        name=rows[0].split()[0]
        rig=Bird(name[4:])
        for line in rows[1:]:
            label,*values=line.split()
            v0=v(values)
            offset=v0[:3]
            q=Rotation.from_quat(v0[3:7]).as_matrix()
            scale=v0[7:]
            p=pieces[label]
            r=np.concatenate(p.records)
            f=np.concatenate(p.faces)
            r['pos']=offset+(r['pos']*scale)@q.T
            r['normal']=unit(r['normal']/scale)@q.T
            rig.records.append(r)
            rig.faces.append(f+rig.nv)
            rig.nv+=len(r)
            rig.nt+=len(f)
        out[name]=rig
    assert len(out)==11
    return out
def validate():
    with Image.open(OUT/'Gull.png') as im:
        assert im.size==(1024,1024)
        im.verify()
    files=sorted(OUT.glob('Gull*.bwm'))
    assert len(files)==19
    totals={}
    for path in files:
        count,b0,b1=measure(path)
        if path.stem.endswith('Low'):assert count<440
        assert np.max(np.abs(np.r_[b0,b1]))<92
        totals[path.stem[4:]]=count
    base=sum(totals[k] for k in ('Body','Head','Feet'))
    assert base+totals['Fold']<4000
    assert base+2*totals['ArmL']+2*totals['HandL']<6400
    print('Near',base+totals['Fold'],base+totals['ArmL']*2+totals['HandL']*2,'far',totals['PerchLow'],totals['GlideLow'])
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--atlas',action='store_true')
    args=parser.parse_args()
    if args.check:return validate()
    if args.atlas:plumage.make()
    with tempfile.TemporaryDirectory(dir=HERE) as scratch:
        meshes=parts()
        meshes.update(distant())
        for name,model in meshes.items():
            src=Path(scratch)/(name+'.bwm')
            model.write(src)
            if not name.endswith('Low'):
                bake=HERE.parent/'People'/'bake'
                new=src.with_suffix('.ao')
                subprocess.run([str(bake),str(src),str(new),'2.35','.215','79'],check=True)
                os.replace(new,src)
            measure(src)
            dest=OUT/src.name
            if not dest.is_file() or dest.read_bytes()!=src.read_bytes():os.replace(src,dest)
    validate()
if __name__=='__main__':main()
