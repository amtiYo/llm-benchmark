"""Rebuild all D-series destruction and incoming rounds."""
from wrecks import *
from collapse import collapse
import afterwash

def build():
    for k in range(4):passing(k)
    for name in DETAIL:
        for i in range(3):detail(name,i)
    print('Rendered approaching shells and individual breaks',flush=True)
    for i in range(4):
        close('Blast',i)
        close('Shell',i)
        remote(i)
    print('Rendered close and distant blasts',flush=True)
    for k in range(3):wreck(k);water(k)
    afterwash.build()
    print('Rendered vehicle destruction and water impacts',flush=True)
    for i in range(3):collapse(i)
    for i in range(2):collapse(i,True)
    print('Rendered close and distant collapses',flush=True)

if __name__=='__main__':
    build()
    import check
    check.main()
