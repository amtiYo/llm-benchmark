"""Rebuild the vehicle and airlift audio. Processing is memory-only until export."""
import os
for tag in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[tag]='1'
import flight,ground,surfaces,controls,collision,cairn,main_gun,skua,lucerna,air_warning,span,quad
if __name__=='__main__':
    flight.build()
    ground.build()
    surfaces.build()
    controls.build()
    collision.build()
    cairn.build()
    main_gun.build()
    skua.build()
    lucerna.build()
    air_warning.build()
    span.build()
    quad.build()
    import check
    check.main()
