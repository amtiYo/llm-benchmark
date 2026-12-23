"""Write near and distant mesh pairs and a measured catalog."""
from bundle import *
from slack import spent
from check import measure
from PIL import Image
import argparse

def verify():
    with Image.open(OUT/'Relief.png') as im:
        assert im.size==(2048,2048)
        im.verify()
    rows=['| Mesh | Near triangles | Far triangles | Near bounds min | Near bounds max |',
          '| --- | ---: | ---: | ---: | ---: |']
    for name in ['Cargo','Open','Main','Drogue','Bridle','Spent','Spill']:
        key='Relief'+name
        hi,p0,p1=measure(OUT/(key+'.bwm'))
        lo,q0,q1=measure(OUT/(key+'Low.bwm'))
        assert hi>lo>0,(name,hi,lo)
        if name=='Cargo':
            bounds=p1-p0
            assert np.max(np.abs(bounds-[160,140,125]))<3.
        if name=='Spent':
            assert p0[0]>-510 and p1[0]<96 and p1[2]<85 and p0[2]>-2.3
        fmt=lambda p:', '.join('%.1f'%x for x in p)
        rows.append('| '+key+' | '+str(hi)+' | '+str(lo)+' | '+fmt(p0)+' | '+fmt(p1)+' |')
    (ART/'catalog.md').write_text('# Relief mesh dimensions in centimetres\n\n'+'\n'.join(rows)+'\n')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--atlas',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--no-ao',action='store_true')
    args=parser.parse_args()
    if args.atlas:parafabric.generate()
    if args.check:return verify()
    with tempfile.TemporaryDirectory(dir=ART) as work:
        work=Path(work)
        for low in (True,False):
            rigs=[cargo(low),opened(low),roundWing(low),roundWing(low,True),bridle(low),spent(low),spilling(low)]
            for L in rigs:
                src=work/(L.name+'.bwm')
                L.write(src)
                if not args.no_ao and ('Cargo' in L.name or 'Open' in L.name or 'Spent' in L.name):
                    new=src.with_suffix('.ao')
                    subprocess.run([str(PEOPLE/'bake'),str(src),str(new),'19',str(.21 if low else .37),str(33 if low else 74)],check=True)
                    os.replace(new,src)
                measure(src)
                target=OUT/src.name
                if not target.is_file() or src.read_bytes()!=target.read_bytes():os.replace(src,target)
    verify()
if __name__=='__main__':main()
