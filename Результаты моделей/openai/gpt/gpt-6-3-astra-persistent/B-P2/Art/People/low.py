"""Rebuild or verify the extra single-draw grounded stances only."""
from far import *
import tempfile,importlib.util,sys
def main():
    spec=importlib.util.spec_from_file_location('propscheck',HERE.parent/'Props'/'check.py')
    check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
    outputs=[]
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        for name,args in list(POSES.items())[LOW_FIRST:]:
            base=Path(tmp)/(name+'.bwm')
            dest=base.with_suffix('.ao')
            state(name,args).write(base)
            subprocess.run([str(HERE/'bake'),str(base),str(dest),'10','.31','112'],check=True)
            tri,a,b=check.measure(dest)
            print(name,tri,np.round(a,1),np.round(b,1))
            assert tri<1560 and a[2]>-.61 and b[2]<134
            outputs.append((dest,OUT/base.name))
        for dest,target in outputs:
            changed=not target.exists() or dest.read_bytes()!=target.read_bytes()
            if '--publish' in sys.argv and changed:os.replace(dest,target)
            elif changed:raise RuntimeError('Out of date '+target.name)
if __name__=='__main__':main()
