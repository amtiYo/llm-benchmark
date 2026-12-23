"""Offline authoring pass. No editor or engine commandlets needed."""
import sys
import workshop
import defence,cargo,field,autos,street,quay,softgoods,rooms
from check import check

KIT={}
for group in [defence,cargo,field,autos,street,quay,softgoods,rooms]:
    assert not set(group.MODELS).intersection(KIT)
    KIT.update(group.MODELS)

def main():
    args=list(sys.argv[1:])
    if '--dock' in args:
        import dock
        args.remove('--dock')
        if '--atlas' in args:
            dock.atlasBuild()
            args.remove('--atlas')
        workshop.run(dock.DOCK,args,'Dock')
        if not args:check('Dock')
    else:
        if '--atlas' in args:
            workshop.atlas.build()
            args.remove('--atlas')
        workshop.run(KIT,args)
        if not args:check('Kit')

if __name__=='__main__':main()
