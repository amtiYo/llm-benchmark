"""Rebuild all weather PCM assets and run the silent mix checks."""
import os
for tag in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[tag]='1'
import thunder,rain,wind,check

if __name__=='__main__':
    thunder.build()
    rain.build()
    wind.build()
    check.main()
