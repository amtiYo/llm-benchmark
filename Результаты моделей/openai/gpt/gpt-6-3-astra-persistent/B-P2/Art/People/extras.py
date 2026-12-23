"""Publish added head and hand choices without replacing unaffected snapshots."""
from pathlib import Path
import tempfile,importlib.util,sys
from fieldkit import *
import subprocess,os

HERE=Path(__file__).resolve().parent
def publish(choices,stage=False):
    spec=importlib.util.spec_from_file_location('propscheck',HERE.parent/'Props'/'check.py')
    check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
    blobs=[]
    dest=HERE/'tmp' if stage else OUT
    dest.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        folder=Path(folder)
        for low in (False,True):
            for part in choices(low):
                name=part.name+('Low' if low else '')+'.bwm'
                src=folder/(name+'.src')
                part.write(src)
                target=folder/name
                amount=.31 if low else .49
                radius=3.41 if name.startswith(('ManToss','ManFlick')) else (10 if low else 7.5)
                subprocess.run([str(HERE/'bake'),str(src),str(target),str(radius),str(amount),'112'],check=True)
                t,lo,hi=check.measure(target)
                print(name,t,lo.round(2),hi.round(2))
                blobs.append((target,dest/name))
        for src,target in blobs:
            if not target.is_file() or src.read_bytes()!=target.read_bytes():os.replace(src,target)
if __name__=='__main__':
    if 'heads' in sys.argv:
        from portrait import portraits
        publish(portraits,'--study' in sys.argv)
    if 'hands' in sys.argv:publish(actionHands,'--study' in sys.argv)
